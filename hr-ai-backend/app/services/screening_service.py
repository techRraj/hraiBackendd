import re
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.ai.assistant import match_resume_to_job
from app.models.recruitment import Application, ApplicationStatus, JobPosting


STOPWORDS = {
    "the","and","for","with","from","that","this","are","was","were","been","have",
    "has","had","you","your","our","their","will","shall","would","should","could",
    "can","may","might","must","able","into","over","under","than","then","them",
    "they","there","here","when","where","while","about","also","more","most",
    "any","all","some","such","only","very","own","same","too","just","not",
}


def _keywords(text: str, limit: int = 25) -> set[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.]{2,}", text.lower())
    return {t for t in tokens if t not in STOPWORDS}[:limit] if False else set(
        list({t for t in tokens if t not in STOPWORDS})[:limit]
    )


def keyword_overlap(job_description: str, resume_text: str) -> float:
    job_kw = _keywords(job_description)
    res_kw = _keywords(resume_text)
    if not job_kw:
        return 0.0
    return round(len(job_kw & res_kw) / len(job_kw), 4)


def score_resume(db: Session, job_id: int, resume_text: str) -> dict:
    job = db.get(JobPosting, job_id)
    if not job:
        raise ValueError("Job not found")

    semantic = match_resume_to_job(job.description, resume_text)
    overlap = keyword_overlap(job.description, resume_text)
    final = round((semantic * 0.6) + (overlap * 0.4), 4) * 100
    matched = sorted(_keywords(job.description) & _keywords(resume_text))

    return {
        "job_id": job.id,
        "job_title": job.title,
        "semantic_score": semantic,
        "keyword_score": overlap,
        "final_score": round(final, 2),
        "matched_keywords": matched,
    }


def rank_applications(db: Session, job_id: int) -> list[dict]:
    job = db.get(JobPosting, job_id)
    if not job:
        raise ValueError("Job not found")
    apps = db.scalars(
        select(Application).where(Application.job_id == job_id)
    ).all()
    scored = []
    for a in apps:
        text = a.extracted_text or a.resume_text or ""
        s = score_resume(db, job_id, text) if text else {
            "semantic_score": 0, "keyword_score": 0, "final_score": 0, "matched_keywords": [],
        }
        scored.append({
            "application_id": a.id,
            "candidate_name": a.candidate_name,
            "candidate_email": a.candidate_email,
            "status": a.status.value,
            "final_score": s["final_score"],
            "semantic_score": s["semantic_score"],
            "keyword_score": s["keyword_score"],
            "matched_keywords": s["matched_keywords"],
        })
    return sorted(scored, key=lambda r: r["final_score"], reverse=True)