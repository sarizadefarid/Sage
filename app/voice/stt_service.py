from pathlib import Path

from app.voice.stt_client import transcribe_audio


async def process_voice_message(audio_path: Path) -> str:
    if not audio_path.exists():
        raise FileNotFoundError("Audio faylı tapılmadı.")

    if audio_path.stat().st_size == 0:
        raise ValueError("Audio faylı boşdur.")

    if audio_path.stat().st_size > 25 * 1024 * 1024:
        raise ValueError("Audio faylı 25 MB limitini keçir.")

    transcription = await transcribe_audio(audio_path)

    if not transcription:
        raise ValueError("Səsdən mətn əldə edilmədi.")

    return transcription