# backend/app/ai/assistant.py
from app.ai.embeddings import embed_query, embed_texts
from app.ai.vectorstore import query_chunks
from app.core.config import settings
from openai import NotFoundError
import math

SYSTEM_PROMPT = (
    "You are an HR assistant. Answer only from the provided context. "
    "If the answer is not in the context, say you don't know."
)


def answer_question(question: str, top_k: int = 5) -> dict:
    api_key = settings.OPENROUTER_API_KEY or settings.OPENAI_API_KEY
    
    if not api_key:
        return {"answer": "AI is not configured (missing OPENROUTER_API_KEY).", "sources": []}

    from openai import OpenAI
    
    base_url = "https://openrouter.ai/api/v1" if settings.OPENROUTER_API_KEY else None
    
    client = OpenAI(
        api_key=api_key,
        base_url=base_url
    )

    ctx = query_chunks(embed_query(question), top_k=top_k)
    context_text = "\n\n".join(c["text"] for c in ctx if c["text"])
    
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion: {question}"},
    ]
    
    extra_kwargs = {
        "extra_headers": {
            "HTTP-Referer": "https://hrmsai-mocha.vercel.app",
            "X-Title": "HRMS AI Assistant"
        }
    }

    # Automatic fallback logic
    models_to_try = [
        settings.OPENAI_CHAT_MODEL,
        settings.FALLBACK_CHAT_MODEL
    ]

    for model_id in models_to_try:
        try:
            resp = client.chat.completions.create(
                model=model_id, 
                messages=messages,
                **extra_kwargs
            )
            return {
                "answer": resp.choices[0].message.content or "",
                "sources": [c.get("id", "") for c in ctx],
            }
        except NotFoundError:
            continue
        except Exception as e:
            return {"answer": f"AI Error: {str(e)}", "sources": []}

    return {"answer": "All AI models are unavailable.", "sources": []}


def match_resume_to_job(job_description: str, resume_text: str) -> float:
    job_vec, res_vec = embed_texts([job_description, resume_text])
    dot = sum(a * b for a, b in zip(job_vec, res_vec))
    na = math.sqrt(sum(a * a for a in job_vec))
    nb = math.sqrt(sum(b * b for b in res_vec))
    return round((dot / (na * nb)) if na and nb else 0.0, 4)