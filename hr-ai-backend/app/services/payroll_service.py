from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.payroll import Payroll
from app.schemas.payroll import PayrollCreate


def create(db: Session, data: PayrollCreate) -> Payroll:
    existing = db.scalar(
        select(Payroll).where(
            Payroll.employee_id == data.employee_id,
            Payroll.year == data.year,
            Payroll.month == data.month,
        )
    )
    if existing:
        raise ValueError("Payroll for this period already exists")
    net = (data.base_salary + data.bonus - data.deductions)
    row = Payroll(**data.model_dump(), net_salary=net, status="draft")
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def mark_paid(db: Session, payroll_id: int) -> Payroll:
    row = db.get(Payroll, payroll_id)
    if not row:
        raise ValueError("Payroll not found")
    row.status = "paid"
    db.commit()
    db.refresh(row)
    return row


def list_for_employee(db: Session, employee_id: int):
    return db.scalars(
        select(Payroll).where(Payroll.employee_id == employee_id).order_by(
            Payroll.year.desc(), Payroll.month.desc()
        )
    ).all()