# backend/app/schemas/payroll.py
from pydantic import BaseModel
from typing import Optional
from app.models.payroll import PayrollStatus

class PayrollCreate(BaseModel):
    employee_id: int
    year: int
    month: int
    base_salary: Optional[float] = None
    bonus: Optional[float] = None
    deductions: Optional[float] = None
    net_salary: Optional[float] = None  # ✅ ADD THIS LINE

class PayrollRead(BaseModel):
    id: int
    employee_id: int
    year: int
    month: int
    base_salary: float
    bonus: float
    deductions: float
    net_salary: float
    status: PayrollStatus

    class Config:
        from_attributes = True