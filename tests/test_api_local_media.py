from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from app.api import local_media


async def test_convert_media_returns_processed_audio(monkeypatch):
    process_youtube_link = AsyncMock(return_value="C:/media/converted.mp3")
    monkeypatch.setattr(local_media, "process_youtube_link", process_youtube_link)
    request = local_media.MediaRequest(url="https://youtu.be/example")

    response = await local_media.convert_media(request)

    assert response.path == "C:/media/converted.mp3"
    assert response.media_type == "audio/mpeg"
    process_youtube_link.assert_awaited_once_with(str(request.url))


async def test_convert_media_rejects_non_youtube_urls(monkeypatch):
    process_youtube_link = AsyncMock()
    monkeypatch.setattr(local_media, "process_youtube_link", process_youtube_link)

    with pytest.raises(HTTPException) as exc_info:
        await local_media.convert_media(
            local_media.MediaRequest(url="https://example.com/video")
        )

    assert exc_info.value.status_code == 422
    process_youtube_link.assert_not_awaited()
