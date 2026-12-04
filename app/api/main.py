from contextlib import asynccontextmanager

from aiogram.types import Update
from fastapi import FastAPI, Header, HTTPException, Request

from app.core.config import settings
from app.bot import bot, dp, redis

is_production = settings.ENVIRONMENT.lower() in {"production", "prod"} or settings.VERCEL_ENV == "production"
if is_production and not settings.WEBHOOK_SECRET:
    raise RuntimeError("Production mühitində WEBHOOK_SECRET tələb olunur.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await bot.session.close()
    await dp.storage.close()


app = FastAPI(
    title="Sage Bot API",
    description="API for Sage Telegram Bot",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/")
def root():
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
):
    if not settings.WEBHOOK_SECRET or x_telegram_bot_api_secret_token != settings.WEBHOOK_SECRET:
        raise HTTPException(status_code=403, detail="Forbidden")

    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    update_key = f"telegram:update:{update.update_id}"
    claimed = await redis.set(update_key, "processing", ex=300, nx=True)
    if not claimed:
        return {"ok": True, "duplicate": True}
    try:
        await dp.feed_update(bot, update)
        await redis.set(update_key, "done", ex=86400)
    except Exception:
        await redis.delete(update_key)
        raise
    return {"ok": True}
