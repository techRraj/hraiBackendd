from cmath import log
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
)

from app.schemas.auth import (
    LoginRequest,   
    TokenPair,
    RefreshRequest,
    RegisterRequest,
)

from app.schemas.user import UserRead
from app.services import user_service, audit_service
from app.api.deps import get_current_user

router = APIRouter()

@router.post("/login", response_model=TokenPair)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
):
    user = user_service.authenticate(
        db,
        payload.email,
        payload.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    # Audit log
    audit_service.log(
        db=db,
        actor=user,
        action="auth.login",
        resource_type="user",
        resource_id=str(user.id),
    )

    return TokenPair(
        access_token=create_access_token(
            user.email,
            user.role.value,
        ),
        refresh_token=create_refresh_token(
            user.email,
        ),
    )

@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
):
    try:
        user = user_service.register(db, payload)

        audit_service.log(
            db=db,
            actor=user,
            action="auth.register",
            resource_type="user",
            resource_id=str(user.id),
        )

        return user
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

@router.post("/refresh", response_model=TokenPair)
def refresh(
    payload: RefreshRequest,
    db: Session = Depends(get_db),
):
    try:
        data = decode_token(payload.refresh_token)

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    if data.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong token type",
        )

    user = user_service.get_by_email(
        db,
        data["sub"],
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    return TokenPair(
        access_token=create_access_token(
            user.email,
            user.role.value,
        ),
        refresh_token=create_refresh_token(
            user.email,
        ),
    )

@router.get("/me", response_model=UserRead)
def me(
    current=Depends(get_current_user),
):
    return current

# ⚠️ TEMPORARY TEST ROUTE - DELETE AFTER TESTING
# backend/app/api/v1/auth.py
@router.get("/test-email-sync")
def test_email_sync():
    from app.services.email_service import send_email, _wrap

    print("🔍 SYNC TEST: Starting email send...", flush=True)

    try:
        send_email(
            "rajchourasiya2862002@gmail.com",
            "Sync Test Email",
            _wrap("Test", "<p>This is a synchronous test email.</p>")
        )
        return {"message": "Email send attempted. Check logs."}
    except Exception as e:
        print(f"❌ SYNC TEST FAILED: {e}", flush=True)
        return {"error": str(e)}