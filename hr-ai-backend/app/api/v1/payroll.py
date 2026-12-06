from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role
from app.schemas.payroll import PayrollCreate, PayrollRead
from app.services import payroll_service

router = APIRouter(prefix="/payroll", tags=["payroll"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.post("/", response_model=PayrollRead, status_code=201)
def create(data: PayrollCreate, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        return payroll_service.create(db, data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/employee/{employee_id}", response_model=list[PayrollRead])
def list_for_employee(employee_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    return payroll_service.list_for_employee(db, employee_id)


@router.post("/{payroll_id}/mark-paid", response_model=PayrollRead)
def mark_paid(payroll_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        return payroll_service.mark_paid(db, payroll_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc))