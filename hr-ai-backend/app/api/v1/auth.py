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
@router.get("/test-email-sync")
def test_email_sync():
    """Synchronous test - GUARANTEES log output."""
    from app.services.email_service import _send, _wrap
    import asyncio
    
    log = logging.getLogger(__name__)
    log.info("🔍 SYNC TEST: Starting direct email send...")
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_send(
            "rajchourasiya2862002@gmail.com",
            "Sync Test Email",
            _wrap("Test", "<p>This is a synchronous test email.</p>")
        ))
        loop.close()
        return {"message": "Sync email completed. Check logs."}
    except Exception as e:
        log.error(f"❌ Sync test failed: {e}")
        return {"error": str(e)}