from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role
from app.services import settings_service

router = APIRouter(prefix="/settings", tags=["settings"])
admin_hr = require_roles(Role.admin, Role.hr)
admin_only = require_roles(Role.admin)


class SettingsIn(BaseModel):
    org_name: str | None = None
    working_days_per_week: int | None = None
    annual_leave_days: int | None = None
    sick_leave_days: int | None = None
    payroll_currency: str | None = None


@router.get("/")
def get_settings(db: Session = Depends(get_db), _=Depends(admin_hr)):
    row = settings_service.get_settings_row(db)
    return {
        "org_name": row.org_name,
        "working_days_per_week": row.working_days_per_week,
        "annual_leave_days": row.annual_leave_days,
        "sick_leave_days": row.sick_leave_days,
        "payroll_currency": row.payroll_currency,
    }


@router.patch("/")
def update(data: SettingsIn, db: Session = Depends(get_db), _=Depends(admin_only)):
    row = settings_service.update_settings(db, data.model_dump(exclude_unset=True))
    return {
        "org_name": row.org_name,
        "working_days_per_week": row.working_days_per_week,
        "annual_leave_days": row.annual_leave_days,
        "sick_leave_days": row.sick_leave_days,
        "payroll_currency": row.payroll_currency,
    }