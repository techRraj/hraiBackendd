from datetime import date, datetime
from pydantic import BaseModel, ConfigDict


class AttendanceCreate(BaseModel):
    employee_id: int
    work_date: date
    check_in: datetime | None = None
    check_out: datetime | None = None
    status: str = "present"
    note: str | None = None


class AttendanceRead(AttendanceCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int