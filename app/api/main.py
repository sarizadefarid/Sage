from fastapi import FastAPI

from app.api.routes import chat

app = FastAPI(
    title="Sage Bot API",
    description="API for Sage Telegram Bot",
    version="1.0.0"
)

app.include_router(chat.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )