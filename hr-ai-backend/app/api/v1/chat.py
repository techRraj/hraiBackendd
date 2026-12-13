# backend/app/api/v1/chat.py
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
from app.api.deps import get_current_user
from app.models.user import User
from app.services import rag_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="Your HR policy question")


class SourceItem(BaseModel):
    text: str
    score: Optional[float] = None


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceItem]


@router.post("/ask", response_model=ChatResponse)
def ask_hr_question(
    data: ChatMessage,
    user: User = Depends(get_current_user)
):
    """Ask a natural language question about HR policies."""
    try:
        logger.info(f"💬 HR Query from {user.email}: '{data.message[:80]}...'")
        
        # 1. Retrieve relevant policy context
        context = rag_service.query_policies(data.message)
        
        # 2. Generate AI response using OpenRouter free model
        answer = rag_service.generate_answer(data.message, context)
        
        # 3. Format sources for frontend
        formatted_sources = [
            SourceItem(text=item["text"], score=item.get("score"))
            for item in context
        ]
        
        return ChatResponse(answer=answer, sources=formatted_sources)
        
    except ValueError as e:
        logger.error(f"❌ RAG configuration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI service misconfigured: {str(e)}"
        )
    except Exception as e:
        logger.error(f"❌ Chat endpoint failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="AI assistant temporarily unavailable. Please try again."
        )