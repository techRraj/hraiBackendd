# backend/app/api/v1/reports.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import Role, User
from app.services import reports_service

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """
    Role-based dashboard access:
    - Admin/HR: Full organization-wide KPIs
    - Manager: Department-level KPIs only
    - Employee: Personal KPIs only
    """
    if current_user.role in [Role.admin, Role.hr]:
        # ✅ Full organizational view
        return reports_service.dashboard_kpis(db)
        
    elif current_user.role == Role.manager:
        # ✅ Manager sees only their department's data
        from app.models.employee import Employee
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp or not emp.department_id:
            return {
                "total_employees": 0,
                "total_departments": 0,
                "pending_leave": 0,
                "approved_leave_this_month": 0,
                "payroll_total_this_month": 0,
                "attendance_present_today": 0,
                "attendance_absent_today": 0,
                "message": "No department assigned"
            }
        return reports_service.manager_dashboard_kpis(db, emp.department_id)
        
    else:  # Employee
        # ✅ Employee sees only their own data
        from app.models.employee import Employee
        emp = db.query(Employee).filter(Employee.user_id == current_user.id).first()
        if not emp:
            return {
                "total_employees": 0,
                "total_departments": 0,
                "pending_leave": 0,
                "approved_leave_this_month": 0,
                "payroll_total_this_month": 0,
                "attendance_present_today": 0,
                "attendance_absent_today": 0,
                "message": "No employee record found"
            }
        return reports_service.employee_dashboard_kpis(db, emp.id)


@router.get("/departments/salary")
def department_salary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Only Admin/HR can see salary summaries"""
    if current_user.role not in [Role.admin, Role.hr]:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return reports_service.department_salary_summary(db)