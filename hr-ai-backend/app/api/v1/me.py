from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.attendance import Attendance
from app.models.employee import Employee
from app.models.leave import LeaveRequest
from app.models.payroll import Payroll
from app.models.user import User
from app.schemas.attendance import AttendanceRead
from app.schemas.leave import LeaveRead
from app.schemas.payroll import PayrollRead
from app.core.security import hash_password, verify_password
from pydantic import BaseModel, Field
from typing import Optional
from app.services import user_service
router = APIRouter( tags=["self-service"])


router = APIRouter(tags=["self-service"]) # ✅ No prefix here
class ChangePasswordIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


@router.post("/password", status_code=204)
def change_password(
    data: ChangePasswordIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    if not verify_password(data.current_password, user.hashed_password):
        raise HTTPException(400, "Current password is incorrect")
    user.hashed_password = hash_password(data.new_password)
    db.commit()
def _employee_or_404(db: Session, user: User) -> Employee:
    emp = db.scalar(select(Employee).where(Employee.user_id == user.id))
    if not emp:
        raise HTTPException(404, "No employee record linked to this account")
    return emp


@router.get("/profile")
def my_profile(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    emp = _employee_or_404(db, user)
    return {
        "employee": {
            "id": emp.id, "code": emp.employee_code, "first_name": emp.first_name,
            "last_name": emp.last_name, "job_title": emp.job_title,
            "hire_date": emp.hire_date, "salary": float(emp.salary),
            "department_id": emp.department_id, "phone": emp.phone,
        },
        "user": {"email": user.email, "role": user.role.value},
    }


@router.get("/attendance", response_model=list[AttendanceRead])
def my_attendance(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    emp = _employee_or_404(db, user)
    return db.scalars(
        select(Attendance).where(Attendance.employee_id == emp.id)
        .order_by(Attendance.work_date.desc()).limit(90)
    ).all()


@router.get("/leave", response_model=list[LeaveRead])
def my_leave(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    emp = _employee_or_404(db, user)
    return db.scalars(
        select(LeaveRequest).where(LeaveRequest.employee_id == emp.id)
        .order_by(LeaveRequest.created_at.desc())
    ).all()


@router.get("/payslips", response_model=list[PayrollRead])
def my_payslips(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    emp = _employee_or_404(db, user)
    return db.scalars(
        select(Payroll).where(Payroll.employee_id == emp.id)
        .order_by(Payroll.year.desc(), Payroll.month.desc())
    ).all()

@router.get("/leave/balance")
def my_leave_balance(
    year:  Optional[int] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    from datetime import date
    from app.services import leave_balance_service
    emp = _employee_or_404(db, user)
    y = year or date.today().year
    rows = leave_balance_service.list_for_employee(db, emp.id, y)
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