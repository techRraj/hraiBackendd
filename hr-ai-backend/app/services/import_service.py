import csv
import io
from datetime import date, datetime
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.models.user import Role, User
from app.services import user_service


REQUIRED_COLUMNS = ["email", "first_name", "last_name", "job_title", "hire_date"]
OPTIONAL_COLUMNS = ["password", "salary", "phone", "department_id", "role"]


def csv_template() -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(REQUIRED_COLUMNS + OPTIONAL_COLUMNS)
    w.writerow([
        "jane.doe@example.com", "Jane", "Doe", "Software Engineer",
        "2024-01-15", "Password123!", "50000", "+919876543210", "", "employee",
    ])
    return buf.getvalue()


def _parse_date(value: str) -> date:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Invalid date '{value}' (use YYYY-MM-DD)")


def import_employees(db: Session, file_bytes: bytes) -> dict:
    text = file_bytes.decode("utf-8-sig", errors="ignore")
    reader = csv.DictReader(io.StringIO(text))

    if not reader.fieldnames:
        return {"ok": 0, "errors": [{"row": 0, "error": "Empty file or missing header"}]}

    missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
    if missing:
        return {"ok": 0, "errors": [{"row": 0, "error": f"Missing columns: {', '.join(missing)}"}]}

    ok, errors = 0, []
    for idx, row in enumerate(reader, start=2):  # row 1 = header
        try:
            email = row["email"].strip().lower()
            if not email:
                raise ValueError("email is required")
            if user_service.get_by_email(db, email):
                raise ValueError(f"Email {email} already exists")

            role_str = (row.get("role") or "employee").strip().lower()
            try:
                role = Role(role_str)
            except ValueError:
                raise ValueError(f"Invalid role '{role_str}'")

            password = (row.get("password") or "").strip() or "Welcome@12345"
            if len(password) < 8:
                raise ValueError("password must be at least 8 characters")

            hire_date = _parse_date(row["hire_date"])
            salary_raw = (row.get("salary") or "0").strip() or "0"
            salary = float(salary_raw)
            dept_raw = (row.get("department_id") or "").strip()
            department_id = int(dept_raw) if dept_raw else None

            user = user_service.create_user(
                db, email, password,
                f"{row['first_name'].strip()} {row['last_name'].strip()}", role,
            )

            from sqlalchemy import func, select
            count = db.scalar(select(func.count(Employee.id))) or 0
            emp = Employee(
                user_id=user.id,
                employee_code=f"EMP{count + 1:05d}",
                first_name=row["first_name"].strip(),
                last_name=row["last_name"].strip(),
                job_title=row["job_title"].strip(),
                department_id=department_id,
                hire_date=hire_date,
                salary=salary,
                phone=(row.get("phone") or "").strip() or None,
            )
            db.add(emp)
            db.commit()
            ok += 1
        except Exception as exc:  # noqa: BLE001
            db.rollback()
            errors.append({"row": idx, "error": str(exc), "email": row.get("email", "")})

    return {"ok": ok, "errors": errors}