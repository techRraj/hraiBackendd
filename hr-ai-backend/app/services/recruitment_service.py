from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.recruitment import JobPosting, Application, ApplicationStatus
from app.schemas.recruitment import JobCreate, ApplicationCreate


def create_job(db: Session, data: JobCreate) -> JobPosting:
    job = JobPosting(**data.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def list_jobs(db: Session, only_open: bool = True):
    stmt = select(JobPosting)
    if only_open:
        stmt = stmt.where(JobPosting.is_open.is_(True))
    return db.scalars(stmt.order_by(JobPosting.created_at.desc())).all()


def create_application(db: Session, data: ApplicationCreate) -> Application:
    app_row = Application(**data.model_dump(), status=ApplicationStatus.applied)
    db.add(app_row)
    db.commit()
    db.refresh(app_row)
    return app_row


def set_status(db: Session, application_id: int, status: ApplicationStatus) -> Application:
    row = db.get(Application, application_id)
    if not row:
        raise ValueError("Application not found")
    row.status = status
    db.commit()
    db.refresh(row)
    return row