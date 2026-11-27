from pathlib import Path

from app.ai.client import client


async def transcribe_audio(audio_path: Path) -> str:
    with audio_path.open("rb") as audio_file:
        transcription = await client.audio.transcriptions.create(
            model="gpt-transcribe",
            file=audio_file,
        )

    return transcription.text.strip()