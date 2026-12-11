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
    """Extract unique keywords, remove stopwords, and return a limited list."""
    if not text:
        return []
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.]{2,}", text.lower())
    unique_tokens = list({t for t in tokens if t not in STOPWORDS})
    return unique_tokens[:limit]

def keyword_overlap(job_description: str, resume_text: str) -> float:
    job_kw = set(_keywords(job_description))
    res_kw = set(_keywords(resume_text))
    if not job_kw:
        return 0.0
    return round(len(job_kw & res_kw) / len(job_kw), 4)

def score_resume(db: Session, job_id: int, resume_text: str) -> dict:
    job = db.get(JobPosting, job_id)
    if not job:
        raise ValueError("Job not found")

    # ✅ Safe AI import with fallback
    semantic = 0.0
    try:
        from app.ai.assistant import match_resume_to_job
        semantic = match_resume_to_job(job.description, resume_text)
    except (ImportError, Exception) as e:
        logger.warning(f"AI scoring failed, using keyword-only: {e}")
        semantic = 0.0

    overlap = keyword_overlap(job.description, resume_text)
    
    # Calculate final score
    final = round((semantic * 0.6) + (overlap * 0.4), 4) * 100
    
    # Get matched keywords for display
    job_kw_set = set(_keywords(job.description))
    res_kw_set = set(_keywords(resume_text))
    matched = sorted(list(job_kw_set & res_kw_set))

    return {
        "job_id": job.id,
        "job_title": job.title,
        "semantic_score": round(semantic, 4),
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
        if text:
            try:
                s = score_resume(db, job_id, text)
            except Exception as e:
                logger.error(f"Error scoring application {a.id}: {e}")
                s = {"semantic_score": 0, "keyword_score": 0, "final_score": 0, "matched_keywords": []}
        else:
            s = {"semantic_score": 0, "keyword_score": 0, "final_score": 0, "matched_keywords": []}
            
        scored.append({
            "application_id": a.id,
            "candidate_name": a.candidate_name,
            "candidate_email": a.candidate_email,
            "status": a.status.value if a.status else "new",
            "final_score": s["final_score"],
            "semantic_score": s["semantic_score"],
            "keyword_score": s["keyword_score"],
            "matched_keywords": s["matched_keywords"],
        })
        
    return sorted(scored, key=lambda r: r["final_score"], reverse=True)