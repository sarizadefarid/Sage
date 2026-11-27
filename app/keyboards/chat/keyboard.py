
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_chat_keyboard(live_voice: bool = False) -> ReplyKeyboardMarkup:
    voice_button = (
        "🎙 Live Voice: ON"
        if live_voice
        else "🎙 Live Voice: OFF"
    )

    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=voice_button)],
            [KeyboardButton(text="🚪 Çıxış")]
        ],
        resize_keyboard=True
    )
