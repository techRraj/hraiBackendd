from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.leave import LeaveStatus
from app.models.user import Role, User
from app.schemas.common import Page
from app.schemas.leave import LeaveCreate, LeaveDecision, LeaveRead
from app.services import leave_service

router = APIRouter(prefix="/leave", tags=["leave"])
admin_hr = require_roles(Role.admin, Role.hr, Role.manager)


@router.post("/", response_model=LeaveRead, status_code=201)
def request_leave(
    data: LeaveCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    emp_id = data.employee_id
    if user.role == Role.employee:
        emp_id = user.employee.id
    try:
        return leave_service.create(db, data, employee_id=emp_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/", response_model=Page[LeaveRead])
def list_requests(
    status: LeaveStatus | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    rows, total = leave_service.list_all(db, status, page, size)
    return Page(items=rows, total=total, page=page, size=size)


@router.post("/{leave_id}/decision", response_model=LeaveRead)
def decide(
    leave_id: int,
    data: LeaveDecision,
    db: Session = Depends(get_db),
    user: User = Depends(admin_hr),
):
    try:
        return leave_service.decide(db, leave_id, data, user.id)
    except ValueError as exc:
        raise HTTPException(400, str(exc))