# backend/app/api/v1/leave.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.leave import LeaveRequest, LeaveStatus
from app.models.user import Role, User
from app.models.employee import Employee
from app.schemas.common import Page
from app.schemas.leave import LeaveCreate, LeaveDecision, LeaveRead
from app.services import leave_service, audit_service, email_service, leave_balance_service
from fastapi.responses import StreamingResponse
from app.utils.excel import to_excel
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["leave"])

admin_hr = require_roles(Role.admin, Role.hr, Role.manager)


class BalanceAdjustIn(BaseModel):
    employee_id: int
    year: int
    leave_type: str
    entitled: int | None = None
    used: int | None = None


@router.post("/balance/adjust")
def adjust_balance(data: BalanceAdjustIn, db: Session = Depends(get_db), _=Depends(admin_hr)):
    row = leave_balance_service.get_or_create(db, data.employee_id, data.year, data.leave_type)
    if row is None:
        raise HTTPException(400, "Cannot adjust balance for unlimited leave type")
    if data.entitled is not None:
        row.entitled = data.entitled
    if data.used is not None:
        row.used = data.used
    db.commit()
    return {
        "employee_id": row.employee_id,
        "leave_type": row.leave_type,
        "year": row.year,
        "entitled": row.entitled,
        "used": row.used,
        "remaining": max(row.entitled - row.used, 0)
    }


@router.get("/balance/{employee_id}")
def get_balance(
    employee_id: int,
    year: int = Query(..., ge=2000),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    rows = leave_balance_service.list_for_employee(db, employee_id, year)
    return [
        {
            "leave_type": r.leave_type,
            "year": r.year,
            "entitled": r.entitled,
            "used": r.used,
            "remaining": max(r.entitled - r.used, 0),
        }
        for r in rows
    ]


@router.post("/{leave_id}/cancel", response_model=LeaveRead)
def cancel_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    try:
        result = leave_service.cancel(db, leave_id, user.id)
        audit_service.log(
            db=db, actor=user, action="leave.cancel",
            resource_type="leave", resource_id=leave_id
        )
        return result
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.post("/", response_model=LeaveRead, status_code=status.HTTP_201_CREATED)
def request_leave(
    data: LeaveCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    try:
        # ✅ Automatically find employee linked to logged-in user
        emp = db.scalar(select(Employee).where(Employee.user_id == user.id))

        if not emp:
            logger.warning(f"User {user.email} (ID: {user.id}) has no employee record")
            raise HTTPException(
                status_code=404,
                detail="No employee record found for your account. Please contact HR."
            )

        # Create leave request using found employee ID
        leave_req = LeaveRequest(
            employee_id=emp.id,
            leave_type=data.leave_type,
            start_date=data.start_date,
            end_date=data.end_date,
            reason=data.reason or "",
            status=LeaveStatus.pending
        )

        db.add(leave_req)
        db.commit()
        db.refresh(leave_req)

        # ✅ SEND EMAIL NOTIFICATION ON SUBMISSION
        try:
            email_service.notify_leave_submitted(
                employee_email=user.email,
                employee_name=f"{emp.first_name} {emp.last_name}",
                leave_type=leave_req.leave_type,
                start=str(leave_req.start_date),
                end=str(leave_req.end_date)
            )
            logger.info(f"📧 Leave submission email queued for {user.email}")
        except Exception as e:
            logger.error(f"❌ Failed to queue leave email: {e}")
            # Don't fail the leave request if email fails

        return leave_req

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Leave request failed for user {user.id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to submit leave request")


@router.get("/", response_model=Page[LeaveRead])
def list_requests(
    status_filter: LeaveStatus | None = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    rows, total = leave_service.list_all(db, status_filter, page, size)
    return Page(items=rows, total=total, page=page, size=size)


@router.post("/{leave_id}/decision", response_model=LeaveRead)
def decide(
    leave_id: int,
    data: LeaveDecision,
    db: Session = Depends(get_db),
    user: User = Depends(admin_hr),
):
    try:
        result = leave_service.decide(db, leave_id, data, user.id)
        audit_service.log(
            db=db, actor=user,
            action=f"leave.{data.status.value}",
            resource_type="leave", resource_id=leave_id
        )

        # Notify employee of decision
        emp = db.get(Employee, result.employee_id)
        if emp and emp.user_id:
            emp_user = db.get(User, emp.user_id)
            if emp_user:
                email_service.notify_leave_decided(
                    emp_user.email,
                    f"{emp.first_name} {emp.last_name}",
                    result.status.value,
                    result.leave_type,
                    str(result.start_date),
                    str(result.end_date),
                )

        return result
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/export/excel")
def export_leave(db: Session = Depends(get_db), _=Depends(admin_hr)):
    rows = db.execute(
        select(LeaveRequest, Employee).join(Employee, Employee.id == LeaveRequest.employee_id)
    ).all()
    return to_excel(
        "leave_requests.xlsx", "Leave",
        ["ID", "Employee", "Code", "Type", "Start", "End", "Status", "Reason"],
        [[l.id, f"{e.first_name} {e.last_name}", e.employee_code, l.leave_type,
          l.start_date, l.end_date, l.status.value, l.reason] for l, e in rows],
    )