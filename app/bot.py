import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis

from app.core.config import settings
from app.handlers import chat, media, start, voice

redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)

storage = RedisStorage(redis=redis)

dp = Dispatcher(storage=storage)

dp.include_router(start.router)
dp.include_router(media.router)
dp.include_router(chat.router)
dp.include_router(voice.router)
bot = Bot(
    token=settings.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=None),
)
