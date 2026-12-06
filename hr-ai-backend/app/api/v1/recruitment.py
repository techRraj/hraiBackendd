from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.recruitment import ApplicationStatus
from app.models.user import Role
from app.schemas.ai import MatchResumeRequest
from app.schemas.recruitment import (
    ApplicationCreate, ApplicationRead, JobCreate, JobRead,
)
from app.services import recruitment_service

router = APIRouter(prefix="/recruitment", tags=["recruitment"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.post("/jobs", response_model=JobRead, status_code=201)
def create_job(data: JobCreate, db: Session = Depends(get_db), _=Depends(admin_hr)):
    return recruitment_service.create_job(db, data)


@router.get("/jobs", response_model=list[JobRead])
def list_jobs(only_open: bool = True, db: Session = Depends(get_db), _=Depends(admin_hr)):
    return recruitment_service.list_jobs(db, only_open)


@router.post("/applications", response_model=ApplicationRead, status_code=201)
def apply(data: ApplicationCreate, db: Session = Depends(get_db)):
    return recruitment_service.create_application(db, data)


@router.post("/applications/{app_id}/status", response_model=ApplicationRead)
def set_status(
    app_id: int, status: ApplicationStatus, db: Session = Depends(get_db), _=Depends(admin_hr)
):
    try:
        return recruitment_service.set_status(db, app_id, status)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@router.post("/applications/match")
def match_resume(payload: MatchResumeRequest, db: Session = Depends(get_db), _=Depends(admin_hr)):
    from app.ai.assistant import match_resume_to_job
    from app.models.recruitment import JobPosting
    job = db.get(JobPosting, payload.job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    score = match_resume_to_job(job.description, payload.resume_text)
    return {"job_id": job.id, "match_score": score}