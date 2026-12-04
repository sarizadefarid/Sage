from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.ai_services import generate_response
from app.repositories import chat_repositories


async def process_message(user_id: int, message: str, db: AsyncSession) -> str:
    try:
        history = await get_history(user_id, db)
        conversation_history = [{"role": item.role, "content": item.content} for item in history]
        ai_response = await generate_response(user_message=message, conversation_history=conversation_history)
        await save_chat_message(user_id=user_id, role="user", content=message, db=db)
        await save_chat_message(user_id=user_id, role="assistant", content=ai_response, db=db)
        await db.commit()
        return ai_response
    except Exception:
        await db.rollback()
        raise


async def get_history(user_id: int, db: AsyncSession):
    history = await chat_repositories.find_by_user_id(user_id, db)
    return history[-20:]


async def save_chat_message(user_id: int, role: str, content: str, db: AsyncSession):
    return await chat_repositories.save_message(
        user_id=user_id, role=role, content=content, db=db
    )
