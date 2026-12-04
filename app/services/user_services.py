from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.repositories import user_repositories


async def get_or_create_user(
    telegram_id: int,
    username: str | None,
    first_name: str | None,
    db: AsyncSession
) -> User:

    user = await user_repositories.get_by_telegram_id(
        telegram_id,
        db
    )

    if user is None:
        try:
            user = await user_repositories.create_user(telegram_id, username, first_name, db)
        except IntegrityError:
            # Paralel sorğu istifadəçini artıq yaratmış ola bilər.
            await db.rollback()
            user = await user_repositories.get_by_telegram_id(telegram_id, db)
            if user is None:
                raise

    return user
