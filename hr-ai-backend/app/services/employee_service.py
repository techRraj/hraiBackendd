from datetime import date
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.models.user import Role
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services import user_service


def _next_code(db: Session) -> str:
    count = db.scalar(select(func.count(Employee.id))) or 0
    return f"EMP{count + 1:05d}"


def create(db: Session, data: EmployeeCreate) -> Employee:
    if user_service.get_by_email(db, data.email):
        raise ValueError("Email already exists")

    # ✅ Correctly converts string role to Role enum
    user = user_service.create_user(
        db, data.email, data.password, f"{data.first_name} {data.last_name}", Role(data.role)
    )

    emp = Employee(
        user_id=user.id,
        employee_code=_next_code(db),
        first_name=data.first_name,
        last_name=data.last_name,
        job_title=data.job_title,
        department_id=data.department_id,
        hire_date=data.hire_date or date.today(),
        salary=data.salary,
        phone=data.phone,
    )

    db.add(emp)
    db.commit()
    db.refresh(emp)
    return emp


def get(db: Session, employee_id: int) -> Employee | None:
    return db.get(Employee, employee_id)


def list_all(db: Session, page: int = 1, size: int = 20, q: str | None = None):
    stmt = select(Employee)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            (Employee.first_name.ilike(like))
            | (Employee.last_name.ilike(like))
            | (Employee.employee_code.ilike(like))
        )
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.offset((page - 1) * size).limit(size)).all()
    return rows, total


def update(db: Session, employee_id: int, data: EmployeeUpdate) -> Employee:
    emp = db.get(Employee, employee_id)
    if not emp:
        raise ValueError("Employee not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(emp, field, value)
    db.commit()
    db.refresh(emp)
    return emp


def delete(db: Session, employee_id: int) -> None:
    emp = db.get(Employee, employee_id)
    if not emp:
        raise ValueError("Employee not found")
    db.delete(emp)
    db.commit()