from select import select

from fastapi import APIRouter, Depends, HTTPException, logger
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role, User  # Added User import
from app.models.employee import Employee # Added Employee import
from app.schemas.payroll import PayrollCreate, PayrollRead
from app.services import payroll_service, email_service # Added email_service import
from fastapi.responses import StreamingResponse
from app.utils.excel import to_excel

router = APIRouter( tags=["payroll"])
admin_hr = require_roles(Role.admin, Role.hr)


# In your payroll endpoint that returns employee data
@router.get("/employee/{employee_id}")
def get_employee_payroll(employee_id: int, db: Session = Depends(get_db)):
    try:
        payrolls = db.scalars(
            select(payrolls).where(payrolls.employee_id == employee_id)
            .order_by(payrolls.year.desc(), payrolls.month.desc())
        ).all()
        
        # ✅ Safe serialization to prevent 500 on null/decimal issues
        return [
            {
                "id": p.id, "year": p.year, "month": p.month,
                "base_salary": float(p.base_salary) if p.base_salary else 0,
                "bonus": float(p.bonus) if p.bonus else 0,
                "deductions": float(p.deductions) if p.deductions else 0,
                "net_salary": float(p.net_salary) if p.net_salary else 0,
                "status": p.status.value if hasattr(p.status, 'value') else str(p.status)
            } for p in payrolls
        ]
    except Exception as e:
        logger.error(f"Payroll fetch failed: {e}")
        raise HTTPException(500, "Failed to load payroll data")


@router.get("/employee/{employee_id}", response_model=list[PayrollRead])
def list_for_employee(employee_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    return payroll_service.list_for_employee(db, employee_id)


@router.post("/{payroll_id}/mark-paid", response_model=PayrollRead)
def mark_paid(payroll_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        row = payroll_service.mark_paid(db, payroll_id)
        
        # Email Notification: Payroll Paid
        employee = db.get(Employee, row.employee_id)
        if employee:
            # Assuming Employee has a user_id field that links to the User table
            emp_user = db.get(User, employee.user_id)
            
            # Fallback: If user_id is not directly on Employee, you might query by email:
            # emp_user = db.query(User).filter(User.email == employee.email).first()
            
            if emp_user:
                email_service.notify_payroll_paid(
                    emp_user.email,
                    f"{employee.first_name} {employee.last_name}",
                    f"{row.year}-{row.month:02d}",
                    float(row.net_salary),
                    "INR",  # You can make this dynamic via settings_service if needed
                )
                
        return row
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.get("/export/excel")
def export_payroll(db: Session = Depends(get_db), _=Depends(admin_hr)):
    from sqlalchemy import select
    from app.models.employee import Employee
    from app.models.payroll import Payroll
    rows = db.execute(
        select(Payroll, Employee).join(Employee, Employee.id == Payroll.employee_id)
        .order_by(Payroll.year.desc(), Payroll.month.desc())
    ).all()
    return to_excel(
        "payroll.xlsx", "Payroll",
        ["Employee", "Code", "Period", "Base", "Bonus", "Deductions", "Net", "Status"],
        [[f"{e.first_name} {e.last_name}", e.employee_code,
          f"{p.year}-{p.month:02d}", float(p.base_salary), float(p.bonus),
          float(p.deductions), float(p.net_salary), p.status] for p, e in rows],
    )


@router.get("/summary/departments")
def payroll_department_summary(db: Session = Depends(get_db), _=Depends(admin_hr)):
    from app.services import reports_service
    return reports_service.department_salary_summary(db)