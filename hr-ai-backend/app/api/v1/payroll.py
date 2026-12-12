# backend/app/api/v1/payroll.py
from sqlalchemy import select
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging

from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role, User
from app.models.employee import Employee
from app.models.payroll import Payroll
from app.schemas.payroll import PayrollRead
from app.services import payroll_service, email_service
from fastapi.responses import StreamingResponse
from app.utils.excel import to_excel

logger = logging.getLogger(__name__)
router = APIRouter(tags=["payroll"]) # ✅ No prefix here, handled in router.py
admin_hr = require_roles(Role.admin, Role.hr)


@router.get("/employee/{employee_id}", response_model=list[PayrollRead])
def list_for_employee(employee_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    """Get all payroll records for a specific employee (Admin/HR only)."""
    return payroll_service.list_for_employee(db, employee_id)


@router.post("/{payroll_id}/mark-paid", response_model=PayrollRead)
def mark_paid(payroll_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        row = payroll_service.mark_paid(db, payroll_id)
        
        # Email Notification: Payroll Paid
        employee = db.get(Employee, row.employee_id)
        if employee and employee.user_id:
            emp_user = db.get(User, employee.user_id)
            if emp_user:
                email_service.notify_payroll_paid(
                    emp_user.email,
                    f"{employee.first_name} {employee.last_name}",
                    f"{row.year}-{row.month:02d}",
                    float(row.net_salary),
                    "INR",
                )
                
        return row
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.get("/export/excel")
def export_payroll(db: Session = Depends(get_db), _=Depends(admin_hr)):
    rows = db.execute(
        select(Payroll, Employee).join(Employee, Employee.id == Payroll.employee_id)
        .order_by(Payroll.year.desc(), Payroll.month.desc())
    ).all()
    return to_excel(
        "payroll.xlsx", "Payroll",
        ["Employee", "Code", "Period", "Base", "Bonus", "Deductions", "Net", "Status"],
        [[f"{e.first_name} {e.last_name}", e.employee_code,
          f"{p.year}-{p.month:02d}", float(p.base_salary), float(p.bonus),
          float(p.deductions), float(p.net_salary), p.status.value if hasattr(p.status, 'value') else str(p.status)] for p, e in rows],
    )


@router.get("/summary/departments")
def payroll_department_summary(db: Session = Depends(get_db), _=Depends(admin_hr)):
    from app.services import reports_service
    return reports_service.department_salary_summary(db)