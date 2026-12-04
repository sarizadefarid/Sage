from unittest.mock import AsyncMock

from app.api import main


async def test_duplicate_webhook_update_is_not_fed(monkeypatch):
    monkeypatch.setattr(main.settings, "WEBHOOK_SECRET", "test-secret")
    monkeypatch.setattr(main.redis, "set", AsyncMock(return_value=None))
    feed_update = AsyncMock()
    monkeypatch.setattr(main.dp, "feed_update", feed_update)
    request = AsyncMock()
    request.json.return_value = {"update_id": 12345}

    result = await main.telegram_webhook(request, "test-secret")

    assert result == {"ok": True, "duplicate": True}
    feed_update.assert_not_awaited()
