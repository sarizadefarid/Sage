from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


async def get_by_telegram_id(
    telegram_id: int,
    db: AsyncSession
) -> User | None:

    stmt = select(User).where(
        User.telegram_id == telegram_id
    )

    result = await db.execute(stmt)

    return result.scalar_one_or_none()


async def create_user(
    telegram_id: int,
    username: str | None,
    first_name: str | None,
    db: AsyncSession
) -> User:

    new_user = User(
        telegram_id=telegram_id,
        username=username,
        first_name=first_name
    )

    try:
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        return new_user

    except Exception:
        await db.rollback()
        raise