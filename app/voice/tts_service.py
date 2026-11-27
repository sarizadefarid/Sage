from pathlib import Path

from app.voice.tts_client import generate_speech


async def process_text_to_speech(text: str, output_path: Path) -> Path:
    if not text.strip():
        raise ValueError("TTS üçün mətn boşdur.")

    if len(text) > 4096:
        raise ValueError("Mətn TTS üçün çox uzundur.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    await generate_speech(text, output_path)

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise ValueError("Audio faylı yaradılmadı.")

    return output_path