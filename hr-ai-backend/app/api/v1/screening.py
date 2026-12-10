from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.core.database import get_db
from app.models.recruitment import Application, ApplicationStatus, JobPosting
from app.models.user import Role
from app.services import screening_service
from app.utils.resume_parser import extract_text

router = APIRouter(prefix="/screening", tags=["screening"])
admin_hr = require_roles(Role.admin, Role.hr)


@router.get("/jobs")
def jobs_for_screening(db: Session = Depends(get_db), _=Depends(admin_hr)):
    from sqlalchemy import select
    jobs = db.scalars(select(JobPosting).where(JobPosting.is_open.is_(True))).all()
    return [{"id": j.id, "title": j.title, "description": j.description} for j in jobs]


@router.post("/score")
def score_single(
    job_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    try:
        data = file.file.read()
        text = extract_text(file.filename or "resume.txt", data)
        result = screening_service.score_resume(db, job_id, text)
        result["candidate_name"] = file.filename or "Resume"
        return result
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.post("/upload")
def upload_and_score(
    job_id: int = Form(...),
    candidate_name: str = Form(...),
    candidate_email: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(admin_hr),
):
    try:
        data = file.file.read()
        text = extract_text(file.filename or "resume.txt", data)
        app = Application(
            job_id=job_id,
            candidate_name=candidate_name,
            candidate_email=candidate_email,
            resume_filename=file.filename,
            extracted_text=text,
            resume_text=text,
            status=ApplicationStatus.applied,
        )
        db.add(app)
        db.commit()
        db.refresh(app)

        result = screening_service.score_resume(db, job_id, text)
        app.match_score = result["final_score"]
        db.commit()
        return {**result, "application_id": app.id}
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@router.get("/rank/{job_id}")
def rank(job_id: int, db: Session = Depends(get_db), _=Depends(admin_hr)):
    try:
        return screening_service.rank_applications(db, job_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc))