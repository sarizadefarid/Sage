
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
from app.voice.stt_service import process_voice_message
from app.voice.tts_service import process_text_to_speech

router = Router()
logger = logging.getLogger(__name__)


@router.message(ChatStates.waiting_for_message, F.voice)
async def handle_voice_message(message: Message, state: FSMContext):
    incoming_dir = Path("/tmp/sage/audio/incoming")
    outgoing_dir = Path("/tmp/sage/audio/outgoing")

    incoming_dir.mkdir(parents=True, exist_ok=True)
    outgoing_dir.mkdir(parents=True, exist_ok=True)

    audio_path = incoming_dir / f"{uuid4().hex}.ogg"
    speech_dir = outgoing_dir / f"tts_{uuid4().hex}"

    try:
        await message.bot.download(
            message.voice,
            destination=audio_path,
        )

        await message.answer("🎙 Səsin mətnə çevrilir...")

        transcription = await process_voice_message(audio_path)

        telegram_user = message.from_user

        if telegram_user is None:
            raise ValueError("Telegram istifadəçisi müəyyən edilmədi.")

        async with SessionLocal() as db:
            user = await get_or_create_user(
                telegram_id=telegram_user.id,
                username=telegram_user.username,
                first_name=telegram_user.first_name,
                db=db,
            )

            response = await process_message(
                user_id=user.id,
                message=transcription,
                db=db,
            )

        data = await state.get_data()
        live_voice = data.get("live_voice", False)

        if live_voice:
            try:
                speech_files = await process_text_to_speech(
                    response,
                    speech_dir,
                )

                for index, speech_file in enumerate(speech_files):
                    await message.answer_voice(
                        voice=FSInputFile(speech_file),
                        caption="🔊 Sage AI" if index == 0 else None,
                    )

            except Exception:
                logger.exception("TTS failed. Falling back to text.")

                await message.answer(
                    f"🎙 Eşidilən mətn:\n{transcription}\n\n"
                    f"🤖 Sage:\n{response}",
                    parse_mode=None,
                )

        else:
            await message.answer(
                f"🎙 Eşidilən mətn:\n{transcription}\n\n"
                f"🤖 Sage:\n{response}",
                parse_mode=None,
            )

    except Exception:
        logger.exception("Voice message processing failed.")

        await message.answer(
            "Səs mesajını emal edərkən xəta baş verdi."
        )

    finally:
        audio_path.unlink(missing_ok=True)

        if speech_dir.exists():
            shutil.rmtree(speech_dir, ignore_errors=True)
