from functools import lru_cache
from typing import Sequence
from app.core.config import settings


@lru_cache
def _st_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.ST_EMBED_MODEL)


@lru_cache
def _openai_client():
    from openai import OpenAI
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def _provider() -> str:
    """Resolve the effective provider.

    Priority:
      1. Explicit EMBEDDING_PROVIDER env value if set to a valid option and
         its dependency is available.
      2. OPENAI_API_KEY present → openai
      3. sentence-transformers importable → sentence-transformers
      4. otherwise → 'none'
    """
    choice = (settings.EMBEDDING_PROVIDER or "").lower()

    if choice == "openai" and settings.OPENAI_API_KEY:
        return "openai"
    if choice == "sentence-transformers":
        try:
            import sentence_transformers  # noqa: F401
            return "sentence-transformers"
        except ImportError:
            pass

    if settings.OPENAI_API_KEY:
        return "openai"
    try:
        import sentence_transformers  # noqa: F401
        return "sentence-transformers"
    except ImportError:
        return "none"


def embed_texts(texts: Sequence[str]) -> list[list[float]]:
    provider = _provider()
    if provider == "openai":
        client = _openai_client()
        resp = client.embeddings.create(model=settings.OPENAI_EMBED_MODEL, input=list(texts))
        return [d.embedding for d in resp.data]
    if provider == "sentence-transformers":
        model = _st_model()
        return [v.tolist() for v in model.encode(list(texts), normalize_embeddings=True)]
    # Fallback: deterministic hash-based pseudo-embedding so the app never crashes.
    # Scores will be near-random but the pipeline stays functional end-to-end.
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