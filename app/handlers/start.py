from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.database import SessionLocal
from app.keyboards.chat.keyboard import get_chat_keyboard
from app.keyboards.main.inline import settings_keyboard
from app.keyboards.main.reply import main_keyboard
from app.services.user_services import get_or_create_user
from app.states.chat_states import ChatStates

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message):
    telegram_user = message.from_user
    if telegram_user is None:
        return
    async with SessionLocal() as db:
        user = await get_or_create_user(telegram_id=telegram_user.id, username=telegram_user.username,
                                        first_name=telegram_user.first_name, db=db)
    await message.answer(f"Salam, {user.first_name or 'dostum'}! Mən Sage. Sizə necə kömək edə bilərəm?",
                         reply_markup=main_keyboard)


@router.message(Command(commands=["help"]))
async def help_handler(message: Message):
    await message.answer("İstifadə edə biləcəyiniz əmrlər:\n/start — Botu başladın\n/help — Bu məlumatı göstərin")


@router.message(F.text == "ℹ️ Haqqında")
async def about_handler(message: Message):
    await message.answer("Sage şəxsi süni intellekt köməkçinizdir.")


@router.message(F.text == "⚙️ Parametrlər")
async def settings_handler(message: Message):
    await message.answer("Parametrləri buradan idarə edə bilərsiniz:", reply_markup=settings_keyboard)


@router.message(F.text == "🤖 AI ilə söhbət")
async def chat_mode_handler(message: Message, state: FSMContext):
    await state.set_state(ChatStates.waiting_for_message)
    data = await state.get_data()
    live_voice = bool(data.get("live_voice", False))
    await message.answer("AI söhbət rejiminə keçdiniz!", reply_markup=get_chat_keyboard(live_voice))


@router.callback_query(F.data == "settings:language")
async def language_handler(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer("Dil seçimi açıldı!")


@router.callback_query(F.data == "settings:model")
async def model_handler(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer("AI model parametrləri açıldı!")


@router.callback_query(F.data == "settings:clear")
async def clear_handler(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer("Parametrlər sıfırlandı!")


@router.message(F.text.in_({"🎙 Live Voice: ON", "🎙 Live Voice: OFF"}))
async def toggle_live_voice(message: Message, state: FSMContext):
    data = await state.get_data()
    new_mode = not bool(data.get("live_voice", False))
    await state.update_data(live_voice=new_mode)
    status = "aktivləşdirildi" if new_mode else "deaktivləşdirildi"
    await message.answer(f"Live Voice rejimi {status}.", reply_markup=get_chat_keyboard(new_mode))


@router.message(F.text == "🚪 Çıxış")
async def exit_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Söhbət rejimindən çıxdınız!", reply_markup=main_keyboard)
