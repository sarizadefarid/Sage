from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.schemas.chat import ChatMessage, ChatMessageResponse
from app.services.chat_services import get_history, process_message

router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "healthy", "application": "Sage"}


@router.post("/chat")
async def chat_message(chat_message: ChatMessage, db: AsyncSession = Depends(get_db)):
    response = await process_message(
        user_id=chat_message.user_id,
        message=chat_message.message,
        db=db,
    )

    return {"response": response}


@router.get("/chat/history", response_model=list[ChatMessageResponse])
async def chat_history(user_id: int, db: AsyncSession = Depends(get_db)):
    return await get_history(user_id, db)