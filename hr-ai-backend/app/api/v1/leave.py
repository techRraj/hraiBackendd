from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.leave import LeaveStatus
from app.models.user import Role, User
from app.models.employee import Employee  # Added for email lookup
from app.schemas.common import Page
from app.schemas.leave import LeaveCreate, LeaveDecision, LeaveRead
from app.services import leave_service, audit_service, email_service  # Added email_service
from fastapi.responses import StreamingResponse
from app.utils.excel import to_excel
from app.services import leave_balance_service
from pydantic import BaseModel

router = APIRouter(prefix="/leave", tags=["leave"])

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
    return {"employee_id": row.employee_id, "leave_type": row.leave_type,
            "year": row.year, "entitled": row.entitled, "used": row.used,
            "remaining": max(row.entitled - row.used, 0)}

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
        
        # Audit log
        audit_service.log(
            db=db, 
            actor=user, 
            action="leave.cancel", 
            resource_type="leave", 
            resource_id=leave_id
        )
        return result
    except ValueError as exc:
        raise HTTPException(400, str(exc))

@router.post("/", response_model=LeaveRead, status_code=201)
def request_leave(
    data: LeaveCreate, 
    db: Session = Depends(get_db), 
    user: User = Depends(get_current_user)
):
    emp_id = data.employee_id
    if user.role == Role.employee:
        emp_id = user.employee.id
    
    try:
        row = leave_service.create(db, data, employee_id=emp_id)
        
        # Email Notification: Leave Submitted
        employee = db.get(Employee, row.employee_id)
        if employee:
            # Find the user associated with this employee to get their email
            # Note: Assuming Employee model has a user_id or relationship to User
            emp_user = db.query(User).filter(User.email == employee.email).first() # Or use employee.user_id if available
            
            # Fallback: If employee table doesn't have direct user link, we might need to query User by email
            # For now, let's assume we can get the user object via the employee's email or ID
            # A more robust way if you have user_id in Employee model:
            # emp_user = db.get(User, employee.user_id)
            
            if emp_user:
                email_service.notify_leave_submitted(
                    emp_user.email,
                    f"{employee.first_name} {employee.last_name}",
                    row.leave_type,
                    row.start_date.isoformat(),
                    row.end_date.isoformat(),
                )
                
        return row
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
        result = leave_service.decide(db, leave_id, data, user.id)
        
        # Audit log
        audit_service.log(
            db=db, 
            actor=user, 
            action=f"leave.{data.status.value}", 
            resource_type="leave", 
            resource_id=leave_id
        )

        # Email Notification: Leave Decided
        employee = db.get(Employee, result.employee_id)
        if employee:
            emp_user = db.query(User).filter(User.email == employee.email).first()
            if emp_user:
                email_service.notify_leave_decided(
                    emp_user.email,
                    f"{employee.first_name} {employee.last_name}",
                    result.status.value,
                    result.leave_type,
                    result.start_date.isoformat(),
                    result.end_date.isoformat(),
                )
                
        return result
    except ValueError as exc:
        raise HTTPException(400, str(exc))

@router.get("/export/excel")
def export_leave(db: Session = Depends(get_db), _=Depends(admin_hr)):
    from sqlalchemy import select
    from app.models.employee import Employee
    from app.models.leave import LeaveRequest
    rows = db.execute(
        select(LeaveRequest, Employee).join(Employee, Employee.id == LeaveRequest.employee_id)
    ).all()
    return to_excel(
        "leave_requests.xlsx", "Leave",
        ["ID", "Employee", "Code", "Type", "Start", "End", "Status", "Reason"],
        [[l.id, f"{e.first_name} {e.last_name}", e.employee_code, l.leave_type,
          l.start_date, l.end_date, l.status.value, l.reason] for l, e in rows],
    )