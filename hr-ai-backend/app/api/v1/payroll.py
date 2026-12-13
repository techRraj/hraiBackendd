# backend/app/api/v1/payroll.py
from sqlalchemy import select
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import logging

from app.api.deps import require_roles
from app.core.database import get_db
from app.core.database import Base
from app.models.user import Role, User
from app.models.employee import Employee
from app.models.payroll import Payroll, PayrollStatus
from app.schemas.payroll import PayrollCreate, PayrollRead
from app.services import payroll_service, email_service
from fastapi.responses import StreamingResponse
from app.utils.excel import to_excel

logger = logging.getLogger(__name__)
router = APIRouter(tags=["payroll"])
admin_hr = require_roles(Role.admin, Role.hr)

# backend/app/models/payroll.py
from sqlalchemy import Column, Integer, Float, String, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
import enum

# ✅ ADD THIS ENUM DEFINITION
class PayrollStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"
    cancelled = "cancelled"

class Payroll(Base):
    __tablename__ = "payrolls"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    base_salary = Column(Float, default=0)
    bonus = Column(Float, default=0)
    deductions = Column(Float, default=0)
    net_salary = Column(Float, default=0)
    
    # ✅ USE THE NEW ENUM HERE
    status = Column(SAEnum(PayrollStatus), default=PayrollStatus.pending, nullable=False)
    
    employee = relationship("Employee", back_populates="payrolls")
@router.get("/employee/{employee_id}", response_model=list[PayrollRead])
def list_for_employee(employee_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    """Get all payroll records for a specific employee (Admin/HR only)."""
    return payroll_service.list_for_employee(db, employee_id)


@router.post("/", response_model=PayrollRead, status_code=status.HTTP_201_CREATED)
def create_payroll(
    data: PayrollCreate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_hr)
):
    """Generate a new payroll record for an employee."""
    try:
        # Validate employee exists
        emp = db.get(Employee, data.employee_id)
        if not emp:
            raise HTTPException(status_code=404, detail=f"Employee {data.employee_id} not found")

        # Check if payroll already exists for this month/year
        existing = db.scalar(
            select(Payroll).where(
                Payroll.employee_id == data.employee_id,
                Payroll.year == data.year,
                Payroll.month == data.month
            )
        )
        if existing:
            raise HTTPException(
                status_code=409, 
                detail=f"Payroll already exists for {emp.first_name} {emp.last_name} ({data.year}-{data.month})"
            )

        # Calculate net salary if not provided
        net_salary = data.net_salary or (
            float(data.base_salary or 0) + 
            float(data.bonus or 0) - 
            float(data.deductions or 0)
        )

        payroll = Payroll(
            employee_id=data.employee_id,
            year=data.year,
            month=data.month,
            base_salary=data.base_salary,
            bonus=data.bonus,
            deductions=data.deductions,
            net_salary=net_salary,
            status=PayrollStatus.pending
        )

        db.add(payroll)
        db.commit()
        db.refresh(payroll)

        logger.info(f"✅ Payroll created for employee {data.employee_id} ({data.year}-{data.month})")
        return payroll

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to create payroll: {e}")
        raise HTTPException(status_code=500, detail="Failed to create payroll record")


@router.post("/{payroll_id}/mark-paid", response_model=PayrollRead)
def mark_paid(payroll_id: int, db: Session = Depends(get_db), _: User = Depends(admin_hr)):
    """Mark payroll as paid and send notification email."""
    try:
        row = payroll_service.mark_paid(db, payroll_id)
        
        # Send email notification
        employee = db.get(Employee, row.employee_id)
        if employee and employee.user_id:
            emp_user = db.get(User, employee.user_id)
            if emp_user:
                email_service.notify_payroll_paid(
                    emp_user.email,
                    f"{employee.first_name} {employee.last_name}",
                    f"{row.year}-{row.month:02d}",
                    float(row.net_salary),
                    "INR"
                )
                
        return row
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/export/excel")
def export_payroll(db: Session = Depends(get_db), _: User = Depends(admin_hr)):
    rows = db.execute(
        select(Payroll, Employee)
        .join(Employee, Employee.id == Payroll.employee_id)
        .order_by(Payroll.year.desc(), Payroll.month.desc())
    ).all()
    
    return to_excel(
        "payroll.xlsx", "Payroll",
        ["Employee", "Code", "Period", "Base", "Bonus", "Deductions", "Net", "Status"],
        [
            [
                f"{e.first_name} {e.last_name}", 
                e.employee_code,
                f"{p.year}-{p.month:02d}", 
                float(p.base_salary), 
                float(p.bonus),
                float(p.deductions), 
                float(p.net_salary), 
                p.status.value if hasattr(p.status, 'value') else str(p.status)
            ] 
            for p, e in rows
        ],
    )


@router.get("/summary/departments")
def payroll_department_summary(db: Session = Depends(get_db), _: User = Depends(admin_hr)):
    from app.services import reports_service
    return reports_service.department_salary_summary(db)