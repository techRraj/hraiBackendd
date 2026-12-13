from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from app.models.payroll import PayrollStatus

class PayrollCreate(BaseModel):
    employee_id: int
    year: int = Field(ge=2000, le=2100)
    month: int = Field(ge=1, le=12)
    base_salary: Decimal = Decimal("0")
    bonus: Decimal = Decimal("0")
    deductions: Decimal = Decimal("0")


class PayrollRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    employee_id: int
    year: int
    month: int
    base_salary: Decimal
    bonus: Decimal
    deductions: Decimal
    net_salary: Decimal
    status: PayrollStatus