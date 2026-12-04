
import logging
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl

from app.services.media_service import process_youtube_link
from app.voice.tts_service import process_text_to_speech

router = APIRouter()
logger = logging.getLogger(__name__)


class MediaRequest(BaseModel):
    url: HttpUrl


class TTSRequest(BaseModel):
    text: str


@router.post("/youtube")
async def convert_media(request: MediaRequest):
    url = str(request.url)
    hostname = urlsplit(url).hostname or ""

    if (
        hostname != "youtube.com"
        and not hostname.endswith(".youtube.com")
        and hostname != "youtu.be"
    ):
        raise HTTPException(
            status_code=422,
            detail="A YouTube URL is required",
        )

    mp3_path = await process_youtube_link(url)

    return FileResponse(
        mp3_path,
        media_type="audio/mpeg",
        filename="audio.mp3",
    )


@router.post("/tts")
async def generate_tts(request: TTSRequest):
    output_dir = Path(tempfile.gettempdir()) / "sage" / "local_media"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"{uuid4().hex}.ogg"

    try:
        await process_text_to_speech(
            request.text,
            output_path,
        )

        return FileResponse(
            path=output_path,
            media_type="audio/ogg",
            filename="sage_voice.ogg",
        )

    except Exception:
        logger.exception("Local TTS processing failed.")
        raise HTTPException(
            status_code=500,
            detail="TTS processing failed.",
        )

