# backend/app/services/rag_service.py



from typing import List, Dict, Any
from openai import OpenAI
from app.core.config import settings
import logging
import os
print(f"DEBUG ENV: {os.environ.get('OPENROUTER_API_KEY', 'NOT FOUND')}")
logger = logging.getLogger(__name__)

# ✅ Explicitly check for OPENROUTER_API_KEY first, then fallback
AI_KEY = settings.OPENROUTER_API_KEY or settings.OPENAI_API_KEY

if not AI_KEY:
    logger.error("❌ CRITICAL: No AI API Key found!")
    logger.error(f"   OPENROUTER_API_KEY is set: {bool(settings.OPENROUTER_API_KEY)}")
    logger.error(f"   OPENAI_API_KEY is set: {bool(settings.OPENAI_API_KEY)}")
    raise ValueError(
        "AI is not configured. Please set OPENROUTER_API_KEY in your Render Environment Variables."
    )

logger.info("✅ AI Service initialized with OpenRouter")

# Initialize OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=AI_KEY
)

# Initialize Pinecone (optional)
pc = None
index = None
if settings.PINECONE_API_KEY:
    try:
        from pinecone import Pinecone
        pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        index = pc.Index(settings.PINECONE_INDEX)
        logger.info("✅ Pinecone initialized")
    except Exception as e:
        logger.warning(f"⚠️ Pinecone init failed: {e}")


def get_embedding(text: str) -> List[float]:
    """Get embedding using local SentenceTransformer (FREE)."""
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(settings.ST_EMBED_MODEL)
        return model.encode(text).tolist()
    except ImportError:
        raise ValueError("Install sentence-transformers: pip install sentence-transformers")


def upsert_policy(doc_id: str, text: str, metadata: Dict[str, Any] = None):
    """Upsert policy document into Pinecone."""
    if not index:
        logger.warning("⚠️ Pinecone not available. Skipping upsert.")
        return
        
    vector = get_embedding(text)
    index.upsert(vectors=[{
        "id": doc_id,
        "values": vector,
        "metadata": metadata or {"text": text}
    }])
    logger.info(f"✅ Upserted policy: {doc_id}")


def query_policies(question: str, top_k: int = 3) -> List[Dict]:
    """Retrieve relevant policies from Pinecone."""
    if not index:
        return [{"text": "Offline mode: No vector database connected."}]
        
    vector = get_embedding(question)
    results = index.query(vector=vector, top_k=top_k, include_metadata=True)
    
    return [
        {"score": match.score, "text": match.metadata.get("text", "")}
        for match in results.matches
    ]


def generate_answer(question: str, context: List[Dict]) -> str:
    """Generate answer using FREE Llama-3-8B via OpenRouter."""
    context_text = "\n\n".join([c["text"] for c in context])
    
    prompt = f"""You are an HR AI assistant. Answer based ONLY on these policies.
If not found, say "I couldn't find this in our HR policies."

Policies:
{context_text}

Question: {question}
Answer:"""

    try:
        response = client.chat.completions.create(
            model="meta-llama/llama-3-8b-instruct:free",  # ✅ FREE MODEL
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            extra_headers={
                "HTTP-Referer": "https://hrmsai-mocha.vercel.app",
                "X-Title": "HRMS AI Assistant"
            }
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"❌ OpenRouter error: {e}")
        return "Sorry, I'm having trouble connecting to the AI service right now."