
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from aiogram.types import FSInputFile
from pathlib import Path
from shutil import rmtree
from uuid import uuid4

from app.database import SessionLocal
from app.services.chat_services import process_message
from app.services.user_services import get_or_create_user
from app.states.chat_states import ChatStates
from app.utils.telegram import send_long_message
from app.voice.tts_service import process_text_to_speech
import logging

router = Router()


@router.message(Command("exit"), ChatStates.waiting_for_message)
async def exit_chat(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("AI söhbət rejimindən çıxdın.")


@router.message(ChatStates.waiting_for_message, F.text)
async def handle_chat_message(message: Message, state: FSMContext):
    telegram_user = message.from_user
    if telegram_user is None:
        return
    redis = getattr(state.storage, "redis", None)
    if redis is not None:
        key = f"rate:chat:{telegram_user.id}"
        count = await redis.incr(key)
        if count == 1:
            await redis.expire(key, 60)
        if count > 30:
            await message.answer("Çox tez-tez sorğu göndərirsiniz. Bir dəqiqə sonra yenidən yoxlayın.")
            return

    async with SessionLocal() as db:
        user = await get_or_create_user(
            telegram_id=telegram_user.id,
            username=telegram_user.username,
            first_name=telegram_user.first_name,
            db=db,
        )

        response = await process_message(
            user_id=user.id,
            message=message.text,
            db=db,
        )

    live_voice = bool((await state.get_data()).get("live_voice", False))
    if not live_voice:
        await send_long_message(message, response)
        return

    output_dir = Path("/tmp/sage/audio/outgoing") / uuid4().hex
    try:
        speech_files = await process_text_to_speech(response, output_dir)
        for speech_file in speech_files:
            await message.answer_voice(voice=FSInputFile(speech_file))
    except Exception:
        logging.getLogger(__name__).exception("TTS alınmadı; mətn cavabı göndərilir.")
        await send_long_message(message, response)
    finally:
        rmtree(output_dir, ignore_errors=True)
