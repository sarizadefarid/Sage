from pathlib import Path

from app.ai.client import client


async def generate_speech(text: str, output_path: Path) -> None:
    response = await client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice="marin",
        input=text,
        instructions="Speak naturally and clearly.",
        response_format="opus",
    )

    response.write_to_file(output_path)