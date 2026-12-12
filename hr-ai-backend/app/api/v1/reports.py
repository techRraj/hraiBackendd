# backend/app/api/v1/reports.py
from fastapi import APIRouter, Depends,Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import Role, User
from app.models.employee import Employee
from app.services import reports_service

# ✅ FIXED: Removed prefix="/reports" to avoid double prefix (/reports/reports/...)
router = APIRouter(tags=["reports"])

@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Find employee record linked to user
    emp = db.scalar(select(Employee).where(Employee.user_id == current_user.id))
    
    # ADMIN / HR: Full org stats
    if current_user.role in [Role.admin, Role.hr]:
        return reports_service.dashboard_kpis(db)
        
    # MANAGER: Department stats
    elif current_user.role == Role.manager and emp and emp.department_id:
        return reports_service.manager_dashboard_kpis(db, emp.department_id)
        
    # EMPLOYEE: Personal stats
    elif emp:
        return reports_service.employee_dashboard_kpis(db, emp.id)
    
    # FALLBACK: Unlinked users (e.g., system admin without employee row)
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
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return reports_service.department_salary_summary(db)

@router.get("/ai-mode")
def ai_mode():
    try:
        from app.ai.embeddings import provider_name
        return {"embedding_provider": provider_name()}
    except ImportError:
        return {"embedding_provider": "local"}

    # ✅ ADD THIS MISSING ENDPOINT TO FIX THE 404
@router.get("/attendance/monthly")
def attendance_monthly(
    year: int = Query(..., ge=2000),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get monthly attendance summary. Accessible by all roles."""
    try:
        return reports_service.attendance_month_summary(db, year, month)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
