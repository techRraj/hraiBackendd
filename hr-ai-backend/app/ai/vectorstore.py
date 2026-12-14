# backend/app/ai/vectorstore.py
from functools import lru_cache
from app.core.config import settings


@lru_cache
def _index():
    if not settings.PINECONE_API_KEY:
        return None
    from pinecone import Pinecone
    pc = Pinecone(api_key=settings.PINECONE_API_KEY)
    return pc.Index(settings.PINECONE_INDEX)


def upsert_chunks(vectors: list[dict]) -> None:
    idx = _index()
    if not idx:
        return
    idx.upsert(vectors=vectors)


def query_chunks(vector: list[float], top_k: int = 5) -> list[dict]:
    idx = _index()
    if not idx:
        return []
    res = idx.query(vector=vector, top_k=top_k, include_metadata=True)
    return [
        {"id": m.id, "score": m.score, "text": m.metadata.get("text", "")}
        for m in res.matches
    ]