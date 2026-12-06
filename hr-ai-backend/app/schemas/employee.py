from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    job_title: str
    department_id: int | None = None
    hire_date: date
    salary: Decimal = Decimal("0")
    phone: str | None = None


class EmployeeCreate(EmployeeBase):
    email: EmailStr
    password: str = Field(min_length=8)
    role: str = "employee"


class EmployeeUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    job_title: str | None = None
    department_id: int | None = None
    salary: Decimal | None = None
    phone: str | None = None


class EmployeeRead(EmployeeBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    employee_code: str