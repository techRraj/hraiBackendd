from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.security import hash_password, verify_password
from app.models.user import User, Role
from app.schemas.auth import RegisterRequest


def get_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def create_user(
    db: Session, email: str, password: str, full_name: str, role: Role = Role.employee
) -> User:
    user = User(
        email=email.lower(),
        hashed_password=hash_password(password),
        full_name=full_name,
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = get_by_email(db, email)
    if not user or not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def register(db: Session, data: RegisterRequest) -> User:
    if get_by_email(db, data.email):
        raise ValueError("Email already registered")
    return create_user(db, data.email, data.password, data.full_name, data.role)