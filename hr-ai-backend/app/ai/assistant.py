from app.ai.embeddings import embed_query, embed_texts
from app.ai.vectorstore import query_chunks
from app.core.config import settings

SYSTEM_PROMPT = (
    "You are an HR assistant. Answer only from the provided context. "
    "If the answer is not in the context, say you don't know."
)


def answer_question(question: str, top_k: int = 5) -> dict:
    if not settings.OPENAI_API_KEY:
        return {"answer": "AI is not configured (missing OPENAI_API_KEY).", "sources": []}
    from openai import OpenAI
    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    ctx = query_chunks(embed_query(question), top_k=top_k)
    context_text = "\n\n".join(c["text"] for c in ctx if c["text"])
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion: {question}"},
    ]
    resp = client.chat.completions.create(model=settings.OPENAI_CHAT_MODEL, messages=messages)
    return {
        "answer": resp.choices[0].message.content or "",
        "sources": [c["id"] for c in ctx],
    }


def match_resume_to_job(job_description: str, resume_text: str) -> float:
    if not settings.OPENAI_API_KEY:
        return 0.0
    job_vec, res_vec = embed_texts([job_description, resume_text])
    import math
    dot = sum(a * b for a, b in zip(job_vec, res_vec))
    na = math.sqrt(sum(a * a for a in job_vec))
    nb = math.sqrt(sum(b * b for b in res_vec))
    return round((dot / (na * nb)) if na and nb else 0.0, 4)