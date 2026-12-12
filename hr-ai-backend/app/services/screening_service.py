# backend/app/services/screening_service.py
import re
import logging
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.recruitment import Application, JobPosting

logger = logging.getLogger(__name__)

STOPWORDS = {
    "the","and","for","with","from","that","this","are","was","were","been","have",
    "has","had","you","your","our","their","will","shall","would","should","could",
    "can","may","might","must","able","into","over","under","than","then","them",
    "they","there","here","when","where","while","about","also","more","most",
    "any","all","some","such","only","very","own","same","too","just","not",
}

def _keywords(text: str, limit: int = 25) -> list[str]:
    if not text: return []
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.]{2,}", text.lower())
    return list({t for t in tokens if t not in STOPWORDS})[:limit]

def keyword_overlap(job_desc: str, resume_text: str) -> float:
    j_kw, r_kw = set(_keywords(job_desc)), set(_keywords(resume_text))
    return round(len(j_kw & r_kw) / len(j_kw), 4) if j_kw else 0.0

def score_resume(db: Session, job_id: int, resume_text: str) -> dict:
    job = db.get(JobPosting, job_id)
    if not job: raise ValueError("Job not found")

    # ✅ SAFE AI FALLBACK: Prevents 500 crashes on Render
    semantic = 0.0
    try:
        from app.ai.assistant import match_resume_to_job
        semantic = match_resume_to_job(job.description, resume_text)
    except Exception as e:
        logger.warning(f"AI scoring failed, using keyword-only: {e}")

    overlap = keyword_overlap(job.description, resume_text)
    final = round((semantic * 0.6) + (overlap * 0.4), 4) * 100
    
    matched = sorted(list(set(_keywords(job.description)) & set(_keywords(resume_text))))

    return {
        "job_id": job.id, "job_title": job.title,
        "semantic_score": round(semantic, 4), "keyword_score": overlap,
        "final_score": round(final, 2), "matched_keywords": matched,
    }

def rank_applications(db: Session, job_id: int) -> list[dict]:
    job = db.get(JobPosting, job_id)
    if not job: raise ValueError("Job not found")
        
    apps = db.scalars(select(Application).where(Application.job_id == job_id)).all()
    scored = []
    
    for a in apps:
        text = a.extracted_text or a.resume_text or ""
        s = {"semantic_score": 0, "keyword_score": 0, "final_score": 0, "matched_keywords": []}
        
        if text:
            try: 
                s = score_resume(db, job_id, text)
            except Exception as e:
                logger.error(f"Scoring failed for app {a.id}: {e}")
                
        scored.append({
            "application_id": a.id, "candidate_name": a.candidate_name,
            "candidate_email": a.candidate_email,
            "status": a.status.value if a.status else "new",
            **s
        })
        
    return sorted(scored, key=lambda r: r["final_score"], reverse=True)