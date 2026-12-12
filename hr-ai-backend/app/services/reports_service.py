from datetime import date
from calendar import monthrange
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
    start = date(year, month, 1)
    end = date(year, month, monthrange(year, month)[1])

    # ✅ Step 1: Fetch ALL employees independently — guarantees names/codes are never null
    employees = db.execute(
        select(Employee.id, Employee.first_name, Employee.last_name, Employee.employee_code)
        .order_by(Employee.first_name, Employee.last_name)
    ).all()

    # ✅ Step 2: Fetch ONLY attendance records within the date range
    att_rows = db.execute(
        select(
            Attendance.employee_id,
            Attendance.status,
            func.count(Attendance.id).label("cnt")
        )
        .where(Attendance.work_date.between(start, end))
        .group_by(Attendance.employee_id, Attendance.status)
    ).all()

    # ✅ Step 3: Aggregate attendance counts per employee in Python
    att_map: dict[int, dict[str, int]] = {}
    for emp_id, status, count in att_rows:
        if emp_id not in att_map:
            att_map[emp_id] = {"present": 0, "absent": 0, "late": 0, "leave": 0}
        if status in att_map[emp_id]:
            att_map[emp_id][status] += count

    # ✅ Step 4: Build result — every employee included, even with zero attendance
    result = []
    for emp_id, first, last, code in employees:
        stats = att_map.get(emp_id, {"present": 0, "absent": 0, "late": 0, "leave": 0})
        total_days = stats["present"] + stats["absent"] + stats["late"] + stats["leave"]
        result.append({
            "employee_id": emp_id,
            "employee_name": f"{first or ''} {last or ''}".strip() or "Unknown",
            "employee_code": code or "N/A",
            "present": stats["present"],
            "absent": stats["absent"],
            "late": stats["late"],
            "leave": stats["leave"],
            "total_days": total_days,
        })

    return sorted(result, key=lambda r: r["employee_name"])

# backend/app/services/reports_service.py
# ... existing imports and functions ...

def manager_dashboard_kpis(db: Session, department_id: int) -> dict:
    """KPIs scoped to a specific department for managers"""
    from datetime import date
    from sqlalchemy import func, select
    from app.models.attendance import Attendance
    from app.models.employee import Employee
    from app.models.leave import LeaveRequest, LeaveStatus
    from app.models.payroll import Payroll
    
    today = date.today()
    first_of_month = today.replace(day=1)
    
    total_employees = db.scalar(
        select(func.count(Employee.id)).where(Employee.department_id == department_id)
    ) or 0
    
    pending_leave = db.scalar(
        select(func.count(LeaveRequest.id))
        .join(Employee, Employee.id == LeaveRequest.employee_id)
        .where(
            LeaveRequest.status == LeaveStatus.pending,
            Employee.department_id == department_id
        )
    ) or 0
    
    approved_this_month = db.scalar(
        select(func.count(LeaveRequest.id))
        .join(Employee, Employee.id == LeaveRequest.employee_id)
        .where(
            LeaveRequest.status == LeaveStatus.approved,
            LeaveRequest.start_date >= first_of_month,
            Employee.department_id == department_id
        )
    ) or 0
    
    payroll_total = db.scalar(
        select(func.coalesce(func.sum(Payroll.net_salary), 0))
        .join(Employee, Employee.id == Payroll.employee_id)
        .where(
            Payroll.year == today.year,
            Payroll.month == today.month,
            Employee.department_id == department_id
        )
    ) or 0
    
    present_today = db.scalar(
        select(func.count(Attendance.id))
        .join(Employee, Employee.id == Attendance.employee_id)
        .where(
            Attendance.work_date == today,
            Attendance.status == "present",
            Employee.department_id == department_id
        )
    ) or 0
    
    absent_today = db.scalar(
        select(func.count(Attendance.id))
        .join(Employee, Employee.id == Attendance.employee_id)
        .where(
            Attendance.work_date == today,
            Attendance.status == "absent",
            Employee.department_id == department_id
        )
    ) or 0
    
    return {
        "total_employees": total_employees,
        "total_departments": 1,  # Manager only sees their dept
        "pending_leave": pending_leave,
        "approved_leave_this_month": approved_this_month,
        "payroll_total_this_month": float(payroll_total),
        "attendance_present_today": present_today,
        "attendance_absent_today": absent_today,
        "scope": f"Department {department_id}"
    }


def employee_dashboard_kpis(db: Session, employee_id: int) -> dict:
    """Personal KPIs for individual employees"""
    from datetime import date
    from sqlalchemy import func, select
    from app.models.attendance import Attendance
    from app.models.leave import LeaveRequest, LeaveStatus
    from app.models.payroll import Payroll
    
    today = date.today()
    first_of_month = today.replace(day=1)
    
    pending_leave = db.scalar(
        select(func.count(LeaveRequest.id))
        .where(
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.status == LeaveStatus.pending
        )
    ) or 0
    
    approved_this_month = db.scalar(
        select(func.count(LeaveRequest.id))
        .where(
            LeaveRequest.employee_id == employee_id,
            LeaveRequest.status == LeaveStatus.approved,
            LeaveRequest.start_date >= first_of_month
        )
    ) or 0
    
    net_salary = db.scalar(
        select(func.coalesce(func.sum(Payroll.net_salary), 0))
        .where(
            Payroll.employee_id == employee_id,
            Payroll.year == today.year,
            Payroll.month == today.month
        )
    ) or 0
    
    present_today = db.scalar(
        select(func.count(Attendance.id))
        .where(
            Attendance.employee_id == employee_id,
            Attendance.work_date == today,
            Attendance.status == "present"
        )
    ) or 0
    
    absent_today = db.scalar(
        select(func.count(Attendance.id))
        .where(
            Attendance.employee_id == employee_id,
            Attendance.work_date == today,
            Attendance.status == "absent"
        )
    ) or 0
    
    return {
        "total_employees": 1,  # Just themselves
        "total_departments": 0,
        "pending_leave": pending_leave,
        "approved_leave_this_month": approved_this_month,
        "payroll_total_this_month": float(net_salary),
        "attendance_present_today": present_today,
        "attendance_absent_today": absent_today,
        "scope": "personal"
    }