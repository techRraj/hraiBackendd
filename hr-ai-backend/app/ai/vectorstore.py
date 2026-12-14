# backend/app/ai/vectorstore.py
from functools import lru_cache
from app.core.config import settings


@lru_cache
def _index():
    if not settings.PINECONE_API_KEY:
        return None
    
    # ✅ Correct import for new pinecone package
    from pinecone import Pinecone
    
    pc = Pinecone(api_key=settings.PINECONE_API_KEY)
    return pc.Index(settings.PINECONE_INDEX)


def upsert_chunks(vectors: list[dict]) -> None:
    idx = _index()
    if not idx:
        return
    
    try:
        # Use documents.upsert for schema-enabled indexes (new API)
        idx.documents.upsert(documents=vectors)
    except AttributeError:
        # Fallback: index doesn't support documents API, use legacy upsert
        idx.upsert(vectors=vectors)
    except Exception as e:
        # Catch any other Pinecone errors during upsert
        print(f"⚠️ Pinecone upsert failed: {e}")


def query_chunks(vector: list[float], top_k: int = 5) -> list[dict]:
    idx = _index()
    if not idx:
        return []
    
    try:
        # Use documents.search for schema-enabled indexes (new API)
        res = idx.documents.search(
            vector=vector,
            top_k=top_k,
            include_metadata=True
        )
        return [
            {
                "id": m.id,
                "score": m.score,
                # New API returns text in 'fields', legacy in 'metadata'
                "text": m.fields.get("text", "") if hasattr(m, 'fields') else m.metadata.get("text", "")
            }
            for m in res.matches
        ]
    except AttributeError:
        # Fallback: index doesn't support documents API, use legacy query
        res = idx.query(vector=vector, top_k=top_k, include_metadata=True)
        return [
            {"id": m.id, "score": m.score, "text": m.metadata.get("text", "")}
            for m in res.matches
        ]
    except Exception as e:
        # Catch any other Pinecone errors during search
        print(f"⚠️ Pinecone query failed: {e}")
        return []