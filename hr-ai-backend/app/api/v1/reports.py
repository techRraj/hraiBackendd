from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role
from app.schemas.reports import DashboardKPI, DepartmentSalary, AttendanceSummary
from app.services import reports_service

router = APIRouter(prefix="/reports", tags=["reports"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.get("/dashboard", response_model=DashboardKPI)
def dashboard(db: Session = Depends(get_db), _=Depends(admin_hr)):
    return reports_service.dashboard_kpis(db)


@router.get("/departments/salary", response_model=list[DepartmentSalary])
def department_salary(db: Session = Depends(get_db), _=Depends(admin_hr)):
    return reports_service.department_salary_summary(db)


@router.get("/attendance/monthly", response_model=list[AttendanceSummary])
def attendance_monthly(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    return reports_service.attendance_month_summary(db, year, month)
@router.get("/ai-mode")
def ai_mode():
    from app.ai.embeddings import provider_name
    return {"embedding_provider": provider_name()}