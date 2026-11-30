import os
from contextlib import asynccontextmanager

from aiogram.types import Update
from fastapi import FastAPI, Header, HTTPException, Request

from app.api.routes import chat
from app.bot import bot, dp

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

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

app.include_router(chat.router)


@app.get("/")
def root():
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
):
    if WEBHOOK_SECRET and x_telegram_bot_api_secret_token != WEBHOOK_SECRET:
        raise HTTPException(status_code=403, detail="Forbidden")

    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"ok": True}