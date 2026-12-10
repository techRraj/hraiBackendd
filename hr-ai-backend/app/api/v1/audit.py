from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role
from app.services import audit_service

router = APIRouter(prefix="/audit", tags=["audit"])
admin_only = require_roles(Role.admin)


@router.get("/")
def list_audit(
    action: str | None = None,
    resource_type: str | None = None,
    actor_email: str | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    _=Depends(admin_only),
):
    rows, total = audit_service.list_logs(
        db, action=action, resource_type=resource_type,
        actor_email=actor_email, page=page, size=size,
    )
    return {
        "total": total, "page": page, "size": size,
        "items": [
            {
                "id": r.id, "created_at": r.created_at,
                "actor_email": r.actor_email, "action": r.action,
                "resource_type": r.resource_type, "resource_id": r.resource_id,
                "detail": r.detail,
            } for r in rows
        ],
    }