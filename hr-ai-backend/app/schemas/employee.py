from datetime import date
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RoleEnum(str, Enum):
    admin = "admin"
    manager = "manager"
    employee = "employee"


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

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed = {e.value for e in RoleEnum}
        if v not in allowed:
            raise ValueError(f"Role must be one of {allowed}")
        return v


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