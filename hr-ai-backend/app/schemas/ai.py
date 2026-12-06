from pydantic import BaseModel


class AskRequest(BaseModel):
    question: str
    top_k: int = 5


class AskResponse(BaseModel):
    answer: str
    sources: list[str] = []


class PolicyIngestRequest(BaseModel):
    title: str
    content: str
    source: str | None = None


class MatchResumeRequest(BaseModel):
    job_id: int
    resume_text: str