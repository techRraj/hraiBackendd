import json
from typing import Any
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.audit import AuditLog
from app.models.user import User


def log(
    db: Session,
    *,
    actor: User | None,
    action: str,
    resource_type: str,
    resource_id: int | str | None = None,
    detail: dict[str, Any] | str | None = None,
) -> None:
    if isinstance(detail, dict):
        detail = json.dumps(detail, default=str)
    db.add(AuditLog(
        actor_id=actor.id if actor else None,
        actor_email=actor.email if actor else None,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        detail=detail,
    ))
    db.commit()


def list_logs(
    db: Session,
    *,
    action: str | None = None,
    resource_type: str | None = None,
    actor_email: str | None = None,
    page: int = 1,
    size: int = 50,
):
    stmt = select(AuditLog)
    if action:
        stmt = stmt.where(AuditLog.action == action)
    if resource_type:
        stmt = stmt.where(AuditLog.resource_type == resource_type)
    if actor_email:
        stmt = stmt.where(AuditLog.actor_email.ilike(f"%{actor_email}%"))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(
        stmt.order_by(AuditLog.created_at.desc()).offset((page - 1) * size).limit(size)
    ).all()
    return rows, total