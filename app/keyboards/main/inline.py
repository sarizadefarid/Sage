from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

settings_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="Dil",
                callback_data="settings:language"
            ),
            InlineKeyboardButton(
                text="AI modeli",
                callback_data="settings:model"
            )
        ],
        [
            InlineKeyboardButton(
                text="Parametrləri sıfırla",
                callback_data="settings:clear"
            )
        ]
    ]
)
