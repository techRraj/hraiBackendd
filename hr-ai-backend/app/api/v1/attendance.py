from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import Role, User
from app.schemas.attendance import AttendanceCreate, AttendanceRead
from app.services import attendance_service
from fastapi.responses import StreamingResponse
from app.utils.excel import to_excel
router = APIRouter(prefix="/attendance", tags=["attendance"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.post("/", response_model=AttendanceRead, status_code=201)
def create(data: AttendanceCreate, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        return attendance_service.create(db, data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/employee/{employee_id}", response_model=list[AttendanceRead])
def list_for_employee(
    employee_id: int,
    start: date | None = None,
    end: date | None = None,
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    return attendance_service.list_for_employee(db, employee_id, start, end)


@router.get("/summary/{employee_id}")
def summary(
    employee_id: int,
    year: int = Query(..., ge=2000),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    return attendance_service.month_summary(db, employee_id, year, month)

@router.get("/export/excel")
def export_attendance(db: Session = Depends(get_db), _=Depends(admin_hr)):
    from sqlalchemy import select
    from app.models.attendance import Attendance
    from app.models.employee import Employee
    rows = db.execute(
        select(Attendance, Employee).join(Employee, Employee.id == Attendance.employee_id)
        .order_by(Attendance.work_date.desc())
    ).all()
    return to_excel(
        "attendance.xlsx", "Attendance",
        ["Date", "Employee", "Code", "Status", "Check-in", "Check-out", "Note"],
        [[a.work_date, f"{e.first_name} {e.last_name}", e.employee_code,
          a.status, a.check_in, a.check_out, a.note] for a, e in rows],
    )


@router.get("/summary/monthly")
def monthly_summary(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    from app.services import reports_service
    return reports_service.attendance_month_summary(db, year, month)