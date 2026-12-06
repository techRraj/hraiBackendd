from datetime import date
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.attendance import Attendance
from app.schemas.attendance import AttendanceCreate


def create(db: Session, data: AttendanceCreate) -> Attendance:
    existing = db.scalar(
        select(Attendance).where(
            Attendance.employee_id == data.employee_id,
            Attendance.work_date == data.work_date,
        )
    )
    if existing:
        raise ValueError("Attendance already recorded for this day")
    row = Attendance(**data.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_for_employee(db: Session, employee_id: int, start: date | None = None, end: date | None = None):
    stmt = select(Attendance).where(Attendance.employee_id == employee_id)
    if start:
        stmt = stmt.where(Attendance.work_date >= start)
    if end:
        stmt = stmt.where(Attendance.work_date <= end)
    return db.scalars(stmt.order_by(Attendance.work_date.desc())).all()


def month_summary(db: Session, employee_id: int, year: int, month: int) -> dict:
    rows = db.scalars(
        select(Attendance).where(
            Attendance.employee_id == employee_id,
            func.strftime("%Y", Attendance.work_date) == str(year)
            if db.bind.dialect.name == "sqlite"
            else func.extract("year", Attendance.work_date) == year,
            func.strftime("%m", Attendance.work_date) == f"{month:02d}"
            if db.bind.dialect.name == "sqlite"
            else func.extract("month", Attendance.work_date) == month,
        )
    ).all()
    return {
        "present": sum(1 for r in rows if r.status == "present"),
        "absent": sum(1 for r in rows if r.status == "absent"),
        "late": sum(1 for r in rows if r.status == "late"),
        "total": len(rows),
    }