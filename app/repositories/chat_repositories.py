from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_message import ChatMessage


async def find_by_user_id(user_id: int, db: AsyncSession):
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.user_id == user_id)
        .order_by(ChatMessage.created_at.desc())
        .limit(20)
    )

    result = await db.execute(stmt)

    messages = result.scalars().all()

    return list(reversed(messages))


async def save_message(user_id: int, role: str, content: str, db: AsyncSession):
    message = ChatMessage(user_id=user_id, role=role, content=content)

    try:
        db.add(message)
        await db.commit()
        await db.refresh(message)

        return message

    except Exception:
        await db.rollback()
        raise
