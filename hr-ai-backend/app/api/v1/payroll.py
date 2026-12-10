from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role, User  # Added User import
from app.models.employee import Employee # Added Employee import
from app.schemas.payroll import PayrollCreate, PayrollRead
from app.services import payroll_service, email_service # Added email_service import
from fastapi.responses import StreamingResponse
from app.utils.excel import to_excel

router = APIRouter(prefix="/payroll", tags=["payroll"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.post("/", response_model=PayrollRead, status_code=201)
def create(data: PayrollCreate, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        return payroll_service.create(db, data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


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