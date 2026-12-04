import logging
import shutil
from pathlib import Path
from uuid import uuid4

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile, Message

from app.database import SessionLocal
from app.services.chat_services import process_message
from app.services.user_services import get_or_create_user
from app.states.chat_states import ChatStates
from app.utils.telegram import send_long_message
from app.voice.stt_service import process_voice_message
from app.voice.tts_service import process_text_to_speech

router = Router()
logger = logging.getLogger(__name__)
MAX_VOICE_BYTES = 25 * 1024 * 1024
MAX_VOICE_SECONDS = 300


@router.message(ChatStates.waiting_for_message, F.voice)
async def handle_voice_message(message: Message, state: FSMContext):
    voice = message.voice
    telegram_user = message.from_user
    if voice is None or telegram_user is None:
        await message.answer("Səs mesajı və ya istifadəçi məlumatı tapılmadı.")
        return
    if (voice.file_size or 0) > MAX_VOICE_BYTES:
        await message.answer("Səs faylı 25 MB limitini keçir.")
        return
    if voice.duration > MAX_VOICE_SECONDS:
        await message.answer("Səs mesajı 5 dəqiqədən uzun ola bilməz.")
        return

    redis = getattr(state.storage, "redis", None)
    if redis is not None:
        key = f"rate:voice:{telegram_user.id}"
        count = await redis.incr(key)
        if count == 1:
            await redis.expire(key, 60)
        if count > 10:
            await message.answer("Çox tez-tez sorğu göndərirsiniz. Bir dəqiqə sonra yenidən yoxlayın.")
            return

    incoming_dir = Path("/tmp/sage/audio/incoming")
    outgoing_dir = Path("/tmp/sage/audio/outgoing")
    incoming_dir.mkdir(parents=True, exist_ok=True)
    outgoing_dir.mkdir(parents=True, exist_ok=True)
    audio_path = incoming_dir / f"{uuid4().hex}.ogg"
    speech_dir = outgoing_dir / f"tts_{uuid4().hex}"

    try:
        await message.bot.download(voice, destination=audio_path)
        await message.answer("🎙 Səs mətnə çevrilir…")
        transcription = await process_voice_message(audio_path)
        async with SessionLocal() as db:
            user = await get_or_create_user(telegram_id=telegram_user.id, username=telegram_user.username,
                                            first_name=telegram_user.first_name, db=db)
            response = await process_message(user_id=user.id, message=transcription, db=db)

        if (await state.get_data()).get("live_voice", False):
            try:
                speech_files = await process_text_to_speech(response, speech_dir)
                for index, speech_file in enumerate(speech_files):
                    await message.answer_voice(voice=FSInputFile(speech_file),
                                               caption="🔊 Sage AI" if index == 0 else None)
            except Exception:
                logger.exception("TTS alınmadı; mətn cavabı göndərilir.")
                await send_long_message(message, f"🎙 Eşidilən mətn:\n{transcription}\n\n🤖 Sage:\n{response}")
        else:
            await send_long_message(message, f"🎙 Eşidilən mətn:\n{transcription}\n\n🤖 Sage:\n{response}")
    except Exception:
        logger.exception("Səs mesajının emalı uğursuz oldu.")
        await message.answer("Səs mesajını emal edərkən xəta baş verdi. Zəhmət olmasa yenidən cəhd edin.")
    finally:
        audio_path.unlink(missing_ok=True)
        shutil.rmtree(speech_dir, ignore_errors=True)
