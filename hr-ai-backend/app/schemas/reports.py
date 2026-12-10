from pydantic import BaseModel


class DashboardKPI(BaseModel):
    total_employees: int
    total_departments: int
    pending_leave: int
    approved_leave_this_month: int
    payroll_total_this_month: float
    attendance_present_today: int
    attendance_absent_today: int


class DepartmentSalary(BaseModel):
    department_id: int | None
    department_name: str
    employee_count: int
    total_salary: float
    average_salary: float


class AttendanceSummary(BaseModel):
    employee_id: int
    present: int
    absent: int
    late: int
    leave: int
    total_days: int