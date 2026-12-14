# backend/app/ai/embeddings.py
from functools import lru_cache
from typing import Sequence
from app.core.config import settings


@lru_cache
def _st_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.ST_EMBED_MODEL)


@lru_cache
def _openrouter_client():
    """Initialize OpenRouter client for embeddings (if paid key available)."""
    from openai import OpenAI
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=settings.OPENROUTER_API_KEY or settings.OPENAI_API_KEY
    )


def _provider() -> str:
    """Resolve the effective embedding provider."""
    choice = (settings.EMBEDDING_PROVIDER or "").lower()

    # Explicit preference
    if choice == "openrouter" and settings.OPENROUTER_API_KEY:
        return "openrouter"
    if choice == "openai" and settings.OPENAI_API_KEY:
        return "openai"
    if choice == "sentence-transformers":
        try:
            import sentence_transformers  # noqa: F401
            return "sentence-transformers"
        except ImportError:
            pass

    # Auto-detect priority: OpenRouter > Local > OpenAI
    if settings.OPENROUTER_API_KEY:
        return "openrouter"
        
    try:
        import sentence_transformers  # noqa: F401
        return "sentence-transformers"
    except ImportError:
        pass

    if settings.OPENAI_API_KEY:
        return "openai"

    return "none"


def embed_texts(texts: Sequence[str]) -> list[list[float]]:
    provider = _provider()
    
    if provider == "openrouter":
        client = _openrouter_client()
        resp = client.embeddings.create(
            model=settings.OPENAI_EMBED_MODEL, 
            input=list(texts)
        )
        return [d.embedding for d in resp.data]
        
    if provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.embeddings.create(
            model=settings.OPENAI_EMBED_MODEL, 
            input=list(texts)
        )
        return [d.embedding for d in resp.data]
        
    if provider == "sentence-transformers":
        model = _st_model()
        return [v.tolist() for v in model.encode(list(texts), normalize_embeddings=True)]
    
    # Safe fallback: deterministic hash-based pseudo-embedding
    import hashlib
    out = []
    for t in texts:
        h = hashlib.sha256(t.encode("utf-8")).digest()
        out.append([(b - 128) / 128.0 for b in h[:16]] * 24)  # 384-dim
    return out


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]


def provider_name() -> str:
    return _provider()