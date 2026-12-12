# backend/app/api/v1/reports.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import Role, User
from app.models.employee import Employee
from app.services import reports_service

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # 1. Find the employee record linked to this user
    emp = db.scalar(select(Employee).where(Employee.user_id == current_user.id))
    
    # 2. ADMIN / HR: See full organization stats
    if current_user.role in [Role.admin, Role.hr]:
        return reports_service.dashboard_kpis(db)
        
    # 3. MANAGER: See department stats (only if they have a dept)
    elif current_user.role == Role.manager and emp and emp.department_id:
        return reports_service.manager_dashboard_kpis(db, emp.department_id)
        
    # 4. EMPLOYEE: See personal stats (only if they have an employee record)
    elif emp:
        return reports_service.employee_dashboard_kpis(db, emp.id)
    
    # 5. FALLBACK: For admins/users without employee records
    # Prevents 403/500 crashes and shows a clean empty dashboard
    return {
        "total_employees": 0,
        "total_departments": 0,
        "pending_leave": 0,
        "approved_leave_this_month": 0,
        "payroll_total_this_month": 0,
        "attendance_present_today": 0,
        "attendance_absent_today": 0,
        "scope": "unlinked",
        "message": "No employee record found for this account."
    }

@router.get("/departments/salary")
def department_salary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Only Admin/HR can see salary summaries"""
    if current_user.role not in [Role.admin, Role.hr]:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return reports_service.department_salary_summary(db)