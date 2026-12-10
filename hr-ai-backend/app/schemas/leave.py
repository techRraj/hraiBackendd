from datetime import date
from pydantic import BaseModel, ConfigDict, model_validator
from app.models.leave import LeaveStatus


class LeaveCreate(BaseModel):
    employee_id: int
    leave_type: str = "annual"
    start_date: date
    end_date: date
    reason: str | None = None

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on/after start_date")
        return self


class LeaveDecision(BaseModel):
    status: LeaveStatus
    decision_note: str | None = None


class LeaveRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: str | None
    status: LeaveStatus
    decision_note: str | None

    class LeaveBalanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    employee_id: int
    year: int
    leave_type: str
    entitled: int
    used: int

    @property
    def remaining(self) -> int:
        return max(self.entitled - self.used, 0)


class LeaveBalanceReadWithRemaining(LeaveBalanceRead):
    remaining: int