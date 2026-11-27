import logging

from aiogram import F, Router
from aiogram.types import FSInputFile, Message

from app.services.media_service import process_youtube_link

logger = logging.getLogger(__name__)

router = Router()

YOUTUBE_PATTERN = r"^(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+"


@router.message(F.text.regexp(YOUTUBE_PATTERN))
async def handle_youtube_link(message: Message):
    url = message.text.strip()

    status_message = await message.answer("⏳ Audio hazırlanır...")

    try:
        mp3_path = await process_youtube_link(url)

        audio_file = FSInputFile(mp3_path)

        await message.answer_audio(audio=audio_file, caption="Audio hazırdır!")

    except Exception as e:
        await status_message.delete()
        logger.exception(f"Media processing error: {e}")
        await message.answer("❌ Audio hazırlanarkən xəta baş verdi.")