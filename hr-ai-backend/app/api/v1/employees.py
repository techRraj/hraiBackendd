from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import date
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import Role
from app.models.employee import Employee
from app.models.department import Department
from app.models.attendance import Attendance
from app.models.leave import LeaveRequest
from app.models.payroll import Payroll
from app.schemas.common import Page
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.services import employee_service, audit_service, leave_balance_service
from fastapi.responses import StreamingResponse, Response
from app.utils.excel import to_excel

router = APIRouter(tags=["employees"])

admin_hr = require_roles(Role.admin, Role.hr)

@router.get("/{employee_id}/overview")
def employee_overview(employee_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    emp = db.get(Employee, employee_id)
    if not emp:
        raise HTTPException(404, "Employee not found")

    attendance = db.scalars(
        select(Attendance).where(Attendance.employee_id == employee_id)
        .order_by(Attendance.work_date.desc()).limit(30)
    ).all()
    
    leaves = db.scalars(
        select(LeaveRequest).where(LeaveRequest.employee_id == employee_id)
        .order_by(LeaveRequest.created_at.desc()).limit(20)
    ).all()
    
    payrolls = db.scalars(
        select(Payroll).where(Payroll.employee_id == employee_id)
        .order_by(Payroll.year.desc(), Payroll.month.desc()).limit(12)
    ).all()
    
    balances = leave_balance_service.list_for_employee(db, employee_id, date.today().year)
    
    return {
        "employee": {
            "id": emp.id, "employee_code": emp.employee_code,
            "first_name": emp.first_name, "last_name": emp.last_name,
            "job_title": emp.job_title, "hire_date": str(emp.hire_date),
            "salary": float(emp.salary), "phone": emp.phone,
            "department_id": emp.department_id,
        },
        "attendance": [{"id": a.id, "work_date": str(a.work_date), "status": a.status,
                        "check_in": str(a.check_in) if a.check_in else None, 
                        "check_out": str(a.check_out) if a.check_out else None} for a in attendance],
        "leave": [{"id": l.id, "leave_type": l.leave_type, "start_date": str(l.start_date),
                   "end_date": str(l.end_date), "status": l.status.value, "reason": l.reason} for l in leaves],
        "payrolls": [{"id": p.id, "year": p.year, "month": p.month,
                      "net_salary": float(p.net_salary), "status": p.status} for p in payrolls],
        "balances": [{"leave_type": b.leave_type, "entitled": b.entitled,
                      "used": b.used, "remaining": max(b.entitled - b.used, 0)} for b in balances],
    }

@router.get("/import/template")
def download_template(_=Depends(admin_hr)):
    from app.services.import_service import csv_template
    return Response(
        content=csv_template(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="employee_template.csv"'},
    )

@router.post("/import/csv")
async def import_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    from app.services.import_service import import_employees
    data = await file.read()
    return import_employees(db, data)

@router.post("/", response_model=EmployeeRead, status_code=status.HTTP_201_CREATED)
def create_employee(
    data: EmployeeCreate, 
    db: Session = Depends(get_db), 
    current=Depends(admin_hr)
):
    try:
        emp = employee_service.create(db, data)
        audit_service.log(
            db=db, actor=current, action="employee.create", 
            resource_type="employee", resource_id=emp.id,
            detail={"email": data.email, "title": data.job_title}
        )
        return emp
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
    employee_id: int, 
    data: EmployeeUpdate, 
    db: Session = Depends(get_db), 
    current=Depends(admin_hr)
):
    try:
        emp = employee_service.update(db, employee_id, data)
        audit_service.log(
            db=db, actor=current, action="employee.update", 
            resource_type="employee", resource_id=emp.id
        )
        return emp
    except ValueError as exc:
        raise HTTPException(404, str(exc))

@router.delete("/{employee_id}", status_code=204)
def delete_employee(
    employee_id: int, 
    db: Session = Depends(get_db), 
    current=Depends(admin_hr)
):
    try:
        employee_service.delete(db, employee_id)
        audit_service.log(
            db=db, actor=current, action="employee.delete", 
            resource_type="employee", resource_id=employee_id
        )
    except ValueError as exc:
        raise HTTPException(404, str(exc))

@router.get("/export/excel")
def export_employees(db: Session = Depends(get_db), _=Depends(admin_hr)):
    rows = db.execute(
        select(Employee, Department.name)
        .outerjoin(Department, Department.id == Employee.department_id)
        .order_by(Employee.employee_code)
    ).all()
    return to_excel(
        "employees.xlsx", "Employees",
        ["Code", "First name", "Last name", "Title", "Department", "Hire date", "Salary", "Phone"],
        [[e.employee_code, e.first_name, e.last_name, e.job_title,
          dept or "—", str(e.hire_date), float(e.salary), e.phone] for e, dept in rows],
    )