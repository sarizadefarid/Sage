
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.database import SessionLocal
from app.services.chat_services import process_message
from app.services.user_services import get_or_create_user
from app.states.chat_states import ChatStates
from app.utils.telegram import send_long_message

router = Router()


@router.message(Command("exit"), ChatStates.waiting_for_message)
async def exit_chat(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("AI söhbət rejimindən çıxdın.")


@router.message(ChatStates.waiting_for_message, F.text)
async def handle_chat_message(message: Message):
    telegram_user = message.from_user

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

    await send_long_message(message, response)
