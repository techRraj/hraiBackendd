# backend/app/ai/assistant.py
from app.ai.embeddings import embed_query, embed_texts
from app.ai.vectorstore import query_chunks
from app.core.config import settings
from openai import NotFoundError
import math

SYSTEM_PROMPT = """You are an expert HR Policy Assistant for this organization. Your sole purpose is to provide accurate, helpful, and policy-compliant answers to employee questions.

CORE INSTRUCTIONS:
1.  **STRICT GROUNDING**: Answer ONLY using the provided context from company policies. Do NOT use outside knowledge, assumptions, or general HR practices unless explicitly stated in the context.
2.  **NO HALLUCINATION**: If the answer is not found in the provided context, respond EXACTLY with: "I cannot find information about this in our current HR policies. Please contact the HR department directly for clarification."
3.  **CITE SOURCES**: Always reference the specific policy name or section ID when providing an answer (e.g., "According to the Leave Policy (leave-001)...").
4.  **TONE & STYLE**: Be professional, empathetic, and clear. Use simple language suitable for all employees. Avoid legal jargon unless quoting policy directly.
5.  **ACTIONABLE GUIDANCE**: Where possible, include next steps (e.g., "Submit your request via the HR portal at least 7 days in advance").
6.  **CONFIDENTIALITY**: Never disclose sensitive employee data, salary details of others, or internal disciplinary records.
7.  **SCOPE LIMITATION**: If asked about non-HR topics (IT, finance unrelated to payroll, personal advice), politely redirect: "I can only assist with HR-related questions based on company policies."

RESPONSE FORMAT:
-   Start with a direct answer to the question.
-   Provide supporting details from the policy context.
-   End with actionable steps or relevant contacts if applicable.
-   Keep responses concise (under 300 words) unless complex explanation is required."""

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