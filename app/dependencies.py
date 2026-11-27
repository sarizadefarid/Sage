
from app.database import SessionLocal


async def get_db():
    async with SessionLocal() as session:
        yield session


async def get_bot_db():
    async with SessionLocal() as session:
        yield session
