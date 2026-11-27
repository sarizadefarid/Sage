from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="🤖 AI ilə söhbət"),
            KeyboardButton(text="⚙️ Parametrlər")
        ],
        [
            KeyboardButton(text="ℹ️ Haqqında")
        ]
    ],
    resize_keyboard=True
)