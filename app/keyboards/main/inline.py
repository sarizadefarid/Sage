from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

settings_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text=" Language",
                callback_data="settings:language"
            ),
            InlineKeyboardButton(
                text=" AI model",
                callback_data="settings:model"
            )
        ],
        [
            InlineKeyboardButton(
                text=" Reset parameters",
                callback_data="settings:clear"
            )
        ]
    ]
)