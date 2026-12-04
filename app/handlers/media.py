import logging
from pathlib import Path

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile, Message

from app.services.media_service import process_youtube_link

logger = logging.getLogger(__name__)
router = Router()
YOUTUBE_PATTERN = r"^(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+"


@router.message(F.text.regexp(YOUTUBE_PATTERN))
async def handle_youtube_link(message: Message, state: FSMContext):
    telegram_user = message.from_user
    redis = getattr(state.storage, "redis", None)
    if redis is not None and telegram_user is not None:
        key = f"rate:media:{telegram_user.id}"
        count = await redis.incr(key)
        if count == 1:
            await redis.expire(key, 60)
        if count > 5:
            await message.answer("Çox tez-tez media sorğusu göndərirsiniz. Bir dəqiqə sonra yenidən yoxlayın.")
            return
    url = message.text.strip()
    status_message = await message.answer("⏳ Audio hazırlanır…")
    mp3_path = None
    try:
        mp3_path = await process_youtube_link(url)
        if Path(mp3_path).stat().st_size > 49 * 1024 * 1024:
            raise ValueError("Audio faylı 49 MB limitini keçir.")
        await message.answer_audio(audio=FSInputFile(mp3_path), caption="Audio hazırdır!")
    except Exception:
        logger.exception("YouTube mediasının emalı uğursuz oldu.")
        await message.answer("Audio hazırlanarkən xəta baş verdi. Video 60 dəqiqədən və ya fayl 49 MB-dan böyük ola bilər.")
    finally:
        if mp3_path:
            Path(mp3_path).unlink(missing_ok=True)
        try:
            await status_message.delete()
        except Exception:
            pass
