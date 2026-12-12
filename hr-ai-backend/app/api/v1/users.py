from fastapi import APIRouter, Depends, HTTPException, logger
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.core.security import hash_password
from app.models.user import Role, User
from app.schemas.user import UserRead
from pydantic import BaseModel, EmailStr, Field
from app.services import email_service

router = APIRouter( tags=["users"])
admin_only = require_roles(Role.admin)


class UserAdminUpdate(BaseModel):
    full_name: str | None = None
    role: Role | None = None
    is_active: bool | None = None


class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


class AdminResetPasswordIn(BaseModel):
    new_password: str = Field(min_length=8)




@router.get("/")
def list_users(db: Session = Depends(get_db)):
    """
    List all users with SAFE serialization.
    Prevents 500 errors when users have NULL roles or missing names.
    """
    try:
        users = db.query(User).all()
        result = []
        
        for u in users:
            # ✅ Manually build dict to avoid Pydantic validation crashes
            result.append({
                "id": u.id,
                "email": u.email,
                # Handle NULL role gracefully
                "role": u.role.value if u.role else "unknown",
                # Handle missing name fields
                "full_name": (u.full_name or 
                             f"{u.first_name or ''} {u.last_name or ''}".strip() or 
                             "N/A")
            })
            
        return result
        
    except Exception as e:
        logger.error(f"CRITICAL: Failed to list users - {e}")
        raise HTTPException(
            status_code=500, 
            detail="Failed to load users. Check server logs."
        )
@router.patch("/{user_id}", response_model=UserRead)
def update_user(user_id: int, data: UserAdminUpdate, db: Session = Depends(get_db), _=Depends(admin_only)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return user


@router.post("/{user_id}/reset-password", response_model=UserRead)
def reset_password(user_id: int, data: AdminResetPasswordIn, db: Session = Depends(get_db), _=Depends(admin_only)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    
    # Update password
    user.hashed_password = hash_password(data.new_password)
    db.commit()
    db.refresh(user)

    # Email Notification: Password Reset
    email_service.notify_password_reset(user.email, data.new_password)
    
    return user

@router.get("/debug-role")
def debug_role(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return {"email": current_user.email, "role": current_user.role.value if current_user.role else "NULL"}

@router.post("/fix-admin-role")
def fix_admin_role(db: Session = Depends(get_db)):
    from app.models.user import Role, User
    user = db.query(User).filter(User.email == "admin@hr.local").first()
    if user:
        user.role = Role.admin
        db.commit()
        return {"message": "Role updated to admin. Please log out and log back in."}
    return {"message": "Admin user not found."}