from unittest.mock import AsyncMock

from app.api.routes import chat
from app.schemas.chat import ChatMessage


async def test_chat_route_passes_request_to_message_service(monkeypatch):
    process_message = AsyncMock(return_value="Reply")
    monkeypatch.setattr(chat, "process_message", process_message)
    db = object()

    result = await chat.chat_message(
        ChatMessage(user_id=123, message="Hello"),
        db=db,
    )

    assert result == {"response": "Reply"}
    process_message.assert_awaited_once_with(
        user_id=123,
        message="Hello",
        db=db,
    )
