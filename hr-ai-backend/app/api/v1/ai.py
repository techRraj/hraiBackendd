from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.ai.embeddings import embed_texts
from app.ai.assistant import answer_question
from app.ai.vectorstore import upsert_chunks
from app.core.database import get_db
from app.models.policy import PolicyDocument, PolicyChunk
from app.models.user import Role
from app.schemas.ai import AskRequest, AskResponse, PolicyIngestRequest

router = APIRouter(prefix="/ai", tags=["ai"])
admin_hr = require_roles(Role.admin, Role.hr)


def _chunk(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    chunks, i = [], 0
    while i < len(text):
        chunks.append(text[i:i + size])
        i += size - overlap
    return chunks


@router.post("/policies/ingest", status_code=201)
def ingest_policy(
    payload: PolicyIngestRequest, db: Session = Depends(get_db), _=Depends(admin_hr)
):
    doc = PolicyDocument(title=payload.title, source=payload.source, content=payload.content)
    db.add(doc)
    db.flush()
    pieces = _chunk(payload.content)
    vectors = embed_texts(pieces)
    pine_vectors = []
    for idx, (text, vec) in enumerate(zip(pieces, vectors)):
        vector_id = f"doc{doc.id}-chunk{idx}"
        db.add(PolicyChunk(
            document_id=doc.id, chunk_index=idx, text=text, vector_id=vector_id
        ))
        pine_vectors.append({
            "id": vector_id,
            "values": vec,
            "metadata": {"text": text, "document_id": doc.id, "title": doc.title},
        })
    db.commit()
    upsert_chunks(pine_vectors)
    return {"document_id": doc.id, "chunks": len(pieces)}


@router.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest, _=Depends(admin_hr)):
    try:
        return answer_question(payload.question, payload.top_k)
    except Exception as exc:
        raise HTTPException(500, f"AI error: {exc}")