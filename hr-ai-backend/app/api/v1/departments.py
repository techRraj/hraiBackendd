from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.department import Department
from app.models.user import Role
from app.schemas.department import DepartmentCreate, DepartmentRead, DepartmentUpdate

router = APIRouter(prefix="/departments", tags=["departments"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.post("/", response_model=DepartmentRead, status_code=201)
def create(data: DepartmentCreate, db: Session = Depends(get_db), _=Depends(admin_hr)):
    row = Department(**data.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/", response_model=list[DepartmentRead])
def list_all(db: Session = Depends(get_db), _=Depends(admin_hr)):
    return db.scalars(select(Department).order_by(Department.name)).all()


@router.patch("/{dept_id}", response_model=DepartmentRead)
def update(dept_id: int, data: DepartmentUpdate, db: Session = Depends(get_db), _=Depends(admin_hr)):
    row = db.get(Department, dept_id)
    if not row:
        raise HTTPException(404, "Not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{dept_id}", status_code=204)
def delete(dept_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    row = db.get(Department, dept_id)
    if not row:
        raise HTTPException(404, "Not found")
    db.delete(row)
    db.commit()