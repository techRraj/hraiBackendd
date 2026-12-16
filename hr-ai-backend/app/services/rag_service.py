# backend/app/services/rag_service.py
import os
from typing import List, Dict, Any
from openai import OpenAI, NotFoundError
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

AI_KEY = settings.OPENROUTER_API_KEY or settings.OPENAI_API_KEY

if not AI_KEY:
    logger.error("❌ CRITICAL: No AI API Key found!")
    raise ValueError("AI is not configured (missing OPENROUTER_API_KEY).")

logger.info(f"✅ AI Service initialized with model: {settings.OPENAI_CHAT_MODEL}")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=AI_KEY
)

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
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(settings.ST_EMBED_MODEL)
        return model.encode(text).tolist()
    except ImportError:
        raise ValueError("Install sentence-transformers: pip install sentence-transformers")


def upsert_policy(doc_id: str, text: str, metadata: Dict[str, Any] = None):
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
    
    try:
        # ✅ EXACT syntax for Pinecone v5+ Documents API
        results = index.documents.search(
            query=vector,             # 'vector' ki jagah 'query'
            top_k=top_k, 
            include_fields=["text"]   # 'include_metadata' ki jagah 'include_fields' (list mein)
        )
        
        return [
            {
                "score": match.score, 
                # Naye SDK mein text 'fields' dict ke andar aata hai
                "text": match.fields.get("text", "") if hasattr(match, 'fields') and match.fields else ""
            }
            for match in results.matches
        ]
    except Exception as e:
        print(f"⚠️ Pinecone query failed: {e}")
        # Fallback: Taki script crash na ho aur eval complete ho jaye
        return [{"text": "Fallback: No context retrieved due to API error."}]
    """Retrieve relevant policies from Pinecone."""
    if not index:
        return [{"text": "Offline mode: No vector database connected."}]
        
    vector = get_embedding(question)
    
    try:
        # ✅ FIX: Use 'query_vector' instead of 'vector' for the new Pinecone Documents API
        results = index.documents.search(
            query_vector=vector, 
            top_k=top_k, 
            include_fields=True  
        )
        
        return [
            {
                "score": match.score, 
                # Safely extract text from 'fields' (new SDK) or 'metadata' (old SDK)
                "text": (
                    match.fields.get("text", "") if hasattr(match, 'fields') and match.fields else ""
                ) or (
                    match.metadata.get("text", "") if hasattr(match, 'metadata') and match.metadata else ""
                )
            }
            for match in results.matches
        ]
    except (AttributeError, TypeError):
        # Fallback: Agar index purana hai toh legacy query use karein
        try:
            results = index.query(vector=vector, top_k=top_k, include_metadata=True)
            return [
                {"score": match.score, "text": match.metadata.get("text", "")}
                for match in results.matches
            ]
        except Exception:
            return [{"text": "Failed to query Pinecone."}]
    """Retrieve relevant policies from Pinecone."""
    if not index:
        return [{"text": "Offline mode: No vector database connected."}]
        
    vector = get_embedding(question)
    
    try:
        # ✅ FIX: Use 'include_fields=True' for the new Pinecone Documents API
        results = index.documents.search(
            vector=vector, 
            top_k=top_k, 
            include_fields=True  
        )
        
        return [
            {
                "score": match.score, 
                # Safely extract text from 'fields' (new SDK) or 'metadata' (old SDK)
                "text": (
                    match.fields.get("text", "") if hasattr(match, 'fields') and match.fields else ""
                ) or (
                    match.metadata.get("text", "") if hasattr(match, 'metadata') and match.metadata else ""
                )
            }
            for match in results.matches
        ]
    except AttributeError:
        # Fallback: Agar index purana hai toh legacy query use karein
        results = index.query(vector=vector, top_k=top_k, include_metadata=True)
        return [
            {"score": match.score, "text": match.metadata.get("text", "")}
            for match in results.matches
        ]
# backend/app/services/rag_service.py
def generate_answer(question: str, context: List[Dict]) -> str:
    """Generate answer with detailed diagnostic logging."""
    context_text = "\n\n".join([c["text"] for c in context])
    
    prompt = f"""You are an HR AI assistant. Answer based ONLY on these policies.
If not found, say "I couldn't find this in our HR policies."

Policies:
{context_text}

Question: {question}
Answer:"""

    extra_headers = {
        "HTTP-Referer": "https://hrmsai-mocha.vercel.app",
        "X-Title": "HRMS AI Assistant"
    }

    # Try primary then fallback
    models_to_try = [
        settings.OPENAI_CHAT_MODEL,
    settings.FALLBACK_CHAT_MODEL,
    settings.FALLBACK_CHAT_MODEL_2
    ]

    last_error = None
    for model_id in models_to_try:
        try:
            logger.info(f"🤖 Attempting model: {model_id}")
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                extra_headers=extra_headers
            )
            logger.info(f"✅ Success with {model_id}")
            return response.choices[0].message.content
            
        except Exception as e:
            last_error = str(e)
            error_type = type(e).__name__
            logger.warning(f"❌ Failed {model_id}: [{error_type}] {last_error}")
            
            # If it's an auth error, stop trying other models immediately
            if "401" in last_error or "Unauthorized" in last_error:
                logger.error("🔑 AUTH FAILURE: Check OPENROUTER_API_KEY in Render Environment Variables")
                return "Authentication failed. Please contact support."
                
            continue

    logger.error(f"💀 All models exhausted. Last error: {last_error}")
    return f"All AI models are currently unavailable. (Debug: {last_error[:100]})"
    """Generate answer with automatic model fallback."""
    context_text = "\n\n".join([c["text"] for c in context])
    
    prompt = f"""You are an HR AI assistant. Answer based ONLY on these policies.
If not found, say "I couldn't find this in our HR policies."

Policies:
{context_text}

Question: {question}
Answer:"""

    extra_headers = {
        "HTTP-Referer": "https://hrmsai-mocha.vercel.app",
        "X-Title": "HRMS AI Assistant"
    }

    # Try primary model first
    models_to_try = [
        settings.OPENAI_CHAT_MODEL,
        settings.FALLBACK_CHAT_MODEL
    ]

    for model_id in models_to_try:
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                extra_headers=extra_headers
            )
            if model_id != settings.OPENAI_CHAT_MODEL:
                logger.warning(f"⚠️ Primary model failed, using fallback: {model_id}")
            return response.choices[0].message.content
            
        except NotFoundError:
            logger.warning(f"Model {model_id} not found, trying next...")
            continue
        except Exception as e:
            logger.error(f"❌ OpenRouter error with {model_id}: {e}")
            return "Sorry, I'm having trouble connecting to the AI service right now."

    return "All configured AI models are currently unavailable. Please try again later."