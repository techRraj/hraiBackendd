from functools import lru_cache
from typing import Sequence
from app.core.config import settings


@lru_cache
def _st_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.ST_EMBED_MODEL)


def _openai_client():
    from openai import OpenAI
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def embed_texts(texts: Sequence[str]) -> list[list[float]]:
    if settings.EMBEDDING_PROVIDER == "openai":
        client = _openai_client()
        resp = client.embeddings.create(model=settings.OPENAI_EMBED_MODEL, input=list(texts))
        return [d.embedding for d in resp.data]
    model = _st_model()
    return [v.tolist() for v in model.encode(list(texts), normalize_embeddings=True)]


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]