from pydantic import BaseModel, ConfigDict, EmailStr
from app.models.recruitment import ApplicationStatus


class JobCreate(BaseModel):
    title: str
    department_id: int | None = None
    description: str
    location: str | None = None


class JobRead(JobCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_open: bool


class ApplicationCreate(BaseModel):
    job_id: int
    candidate_name: str
    candidate_email: EmailStr
    resume_text: str | None = None


class ApplicationRead(ApplicationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    match_score: float | None
    status: ApplicationStatus