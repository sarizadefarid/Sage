
from aiogram.types import Message


def split_message(text: str, limit: int = 4000) -> list[str]:
    chunks = []

    while len(text) > limit:
        split_at = text.rfind("\n", 0, limit)

        if split_at < limit // 2:
            split_at = text.rfind(" ", 0, limit)

        if split_at < limit // 2:
            split_at = limit

        chunks.append(text[:split_at].strip())
        text = text[split_at:].lstrip()

    if text:
        chunks.append(text)

    return chunks


async def send_long_message(message: Message, text: str) -> None:
    chunks = split_message(text)

    for chunk in chunks:
        await message.answer(
            chunk,
            parse_mode=None
        )
