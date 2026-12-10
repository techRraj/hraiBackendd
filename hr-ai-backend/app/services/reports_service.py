
from datetime import date, datetime
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.attendance import Attendance
from app.models.department import Department
from app.models.employee import Employee
from app.models.leave import LeaveRequest, LeaveStatus
from app.models.payroll import Payroll


def dashboard_kpis(db: Session) -> dict:
    today = date.today()
    first_of_month = today.replace(day=1)

    total_employees = db.scalar(select(func.count(Employee.id))) or 0
    total_departments = db.scalar(select(func.count(Department.id))) or 0
    pending_leave = db.scalar(
        select(func.count(LeaveRequest.id)).where(LeaveRequest.status == LeaveStatus.pending)
    ) or 0
    approved_this_month = db.scalar(
        select(func.count(LeaveRequest.id)).where(
            LeaveRequest.status == LeaveStatus.approved,
            LeaveRequest.start_date >= first_of_month,
        )
    ) or 0
    payroll_total = db.scalar(
        select(func.coalesce(func.sum(Payroll.net_salary), 0)).where(
            Payroll.year == today.year, Payroll.month == today.month
        )
    ) or 0
    present_today = db.scalar(
        select(func.count(Attendance.id)).where(
            Attendance.work_date == today, Attendance.status == "present"
        )
    ) or 0
    absent_today = db.scalar(
        select(func.count(Attendance.id)).where(
            Attendance.work_date == today, Attendance.status == "absent"
        )
    ) or 0

    return {
        "total_employees": total_employees,
        "total_departments": total_departments,
        "pending_leave": pending_leave,
        "approved_leave_this_month": approved_this_month,
        "payroll_total_this_month": float(payroll_total),
        "attendance_present_today": present_today,
        "attendance_absent_today": absent_today,
    }


def department_salary_summary(db: Session) -> list[dict]:
    stmt = (
        select(
            Department.id,
            Department.name,
            func.count(Employee.id),
            func.coalesce(func.sum(Employee.salary), 0),
            func.coalesce(func.avg(Employee.salary), 0),
        )
        .outerjoin(Employee, Employee.department_id == Department.id)
        .group_by(Department.id, Department.name)
        .order_by(Department.name)
    )
    rows = db.execute(stmt).all()
    result = [
        {
            "department_id": r[0],
            "department_name": r[1],
            "employee_count": r[2],
            "total_salary": float(r[3]),
            "average_salary": float(r[4]),
        }
        for r in rows
    ]
    unassigned = db.execute(
        select(
            func.count(Employee.id),
            func.coalesce(func.sum(Employee.salary), 0),
            func.coalesce(func.avg(Employee.salary), 0),
        ).where(Employee.department_id.is_(None))
    ).first()
    if unassigned and unassigned[0]:
        result.append({
            "department_id": None,
            "department_name": "Unassigned",
            "employee_count": unassigned[0],
            "total_salary": float(unassigned[1]),
            "average_salary": float(unassigned[2]),
        })
    return result


def attendance_month_summary(db: Session, year: int, month: int) -> list[dict]:
    from calendar import monthrange
    from sqlalchemy import extract

    start = date(year, month, 1)
    end = date(year, month, monthrange(year, month)[1])

    rows = db.execute(
        select(
            Employee.id,
            Employee.first_name,
            Employee.last_name,
            Employee.employee_code,
            Attendance.status,
            func.count(Attendance.id),
        )
        .join(Attendance, Attendance.employee_id == Employee.id, isouter=True)
        .where(Attendance.work_date.between(start, end))
        .group_by(Employee.id, Attendance.status)
    ).all()

    agg: dict[int, dict] = {}
    for emp_id, first, last, code, status, count in rows:
        entry = agg.setdefault(emp_id, {
            "employee_id": emp_id,
            "employee_name": f"{first} {last}",
            "employee_code": code,
            "present": 0, "absent": 0, "late": 0, "leave": 0,
        })
        if status in entry:
            entry[status] = count

    for entry in agg.values():
        entry["total_days"] = entry["present"] + entry["absent"] + entry["late"] + entry["leave"]
    return sorted(agg.values(), key=lambda r: r["employee_name"])