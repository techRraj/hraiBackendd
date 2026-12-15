# backend/app/api/v1/ai.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.api.deps import get_current_user
from app.models.user import User
from app.ai.assistant import answer_question
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["ai"])


class AiQuestion(BaseModel):
    question: str


@router.post("/ask")
def ask_ai(
    data: AiQuestion,
    current_user: User = Depends(get_current_user)  # ✅ Only requires valid auth token
):
    """Answer HR questions based on company policies. Accessible to ALL roles."""
    try:
        logger.info(f"💬 AI Query from {current_user.email} ({current_user.role}): '{data.question[:80]}...'")
        
        result = answer_question(data.question)
        
        # Handle case where RAG returns empty or error
        if not result.get("answer"):
            raise HTTPException(status_code=503, detail="AI service returned no response")
            
        return result
        
    except Exception as e:
        logger.error(f"❌ AI endpoint failed for {current_user.email}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="AI assistant temporarily unavailable. Please try again."
        )