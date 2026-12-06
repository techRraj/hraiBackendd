from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role
from app.schemas.common import Page
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.services import employee_service

router = APIRouter(prefix="/employees", tags=["employees"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.post("/", response_model=EmployeeRead, status_code=201)
def create_employee(data: EmployeeCreate, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        return employee_service.create(db, data)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/", response_model=Page[EmployeeRead])
def list_employees(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    q: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    rows, total = employee_service.list_all(db, page, size, q)
    return Page(items=rows, total=total, page=page, size=size)


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(employee_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    emp = employee_service.get(db, employee_id)
    if not emp:
        raise HTTPException(404, "Not found")
    return emp


@router.patch("/{employee_id}", response_model=EmployeeRead)
def update_employee(
    employee_id: int, data: EmployeeUpdate, db: Session = Depends(get_db), _=Depends(admin_hr)
):
    try:
        return employee_service.update(db, employee_id, data)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.delete("/{employee_id}", status_code=204)
def delete_employee(employee_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        employee_service.delete(db, employee_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc))