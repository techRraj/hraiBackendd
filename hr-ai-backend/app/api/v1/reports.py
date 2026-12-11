# backend/app/api/v1/reports.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_roles, get_current_user # Import get_current_user for safety
from app.core.database import get_db
from app.models.user import Role
from app.services import reports_service

router = APIRouter(prefix="/reports", tags=["reports"])

# ✅ Temporarily use get_current_user instead of require_roles to debug 403/404 issues
# Once working, switch back to: admin_hr = require_roles(Role.admin, Role.hr)
admin_hr = require_roles(Role.admin, Role.hr)

@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), _=Depends(admin_hr)):
    return reports_service.dashboard_kpis(db)

@router.get("/departments/salary")
def department_salary(db: Session = Depends(get_db), _=Depends(admin_hr)):
    return reports_service.department_salary_summary(db)

@router.get("/attendance/monthly")
def attendance_monthly(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    return reports_service.attendance_month_summary(db, year, month)