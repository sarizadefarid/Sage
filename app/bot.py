import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv

from app.handlers import chat, media, start, voice
from app.handlers.chat import router as chat_router
from app.handlers.media import router as media_router

# Sage layihəsinin əsas qovluğunu tapırıq
BASE_DIR = Path(__file__).resolve().parent.parent

# .env faylını oxuyuruq
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN tapilmadi!")

dp = Dispatcher()

dp.include_router(start.router)
dp.include_router(chat.router)
dp.include_router(media.router)
dp.include_router(voice.router)


bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))


async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())