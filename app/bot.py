import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.redis import RedisStorage
from dotenv import load_dotenv
from redis.asyncio import Redis

from app.handlers import chat, media, start, voice

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")
REDIS_URL = os.getenv("REDIS_URL")

if not REDIS_URL:
    raise ValueError("REDIS_URL tapilmadi!")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN tapilmadi!")

redis = Redis.from_url(
    REDIS_URL,
    decode_responses=True,
)

storage = RedisStorage(redis=redis)

dp = Dispatcher(storage=storage)

dp.include_router(start.router)
dp.include_router(chat.router)
dp.include_router(voice.router)
dp.include_router(media.router)
bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode="HTML"),
)
