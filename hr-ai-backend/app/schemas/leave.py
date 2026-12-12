# backend/app/schemas/leave.py
from datetime import date
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.models.leave import LeaveStatus


class LeaveCreate(BaseModel):
    """Schema for creating a new leave request."""
    
    # ✅ FIXED: Import Field from pydantic, NOT dataclasses
    leave_type: str = Field(..., description="Type of leave (e.g., Sick, Casual)")
    start_date: date = Field(..., description="Start date in YYYY-MM-DD format")
    end_date: date = Field(..., description="End date in YYYY-MM-DD format")
    reason: Optional[str] = Field(default="", description="Reason for leave")

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class LeaveDecision(BaseModel):
    """Schema for approving/rejecting a leave request."""
    status: LeaveStatus
    decision_note: Optional[str] = None


class LeaveRead(BaseModel):
    """Schema for returning leave request details."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: Optional[str]
    status: LeaveStatus
    decision_note: Optional[str]


class LeaveBalanceRead(BaseModel):
    """Schema for employee leave balance."""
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
    """Extended balance schema that explicitly includes remaining days."""
    remaining: int