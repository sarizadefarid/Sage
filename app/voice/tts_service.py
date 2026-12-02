
import logging
import re
import shutil
from pathlib import Path
from uuid import uuid4

from app.voice.tts_client import generate_speech

logger = logging.getLogger(__name__)

MAX_CHUNK_SIZE = 3500


def split_text(text: str) -> list[str]:
    text = text.strip()

    if not text:
        return []

    sentences = re.split(r"(?<=[.!?؟])\s+", text)

    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        candidate = f"{current} {sentence}".strip()

        if len(candidate) <= MAX_CHUNK_SIZE:
            current = candidate
            continue

        if current:
            chunks.append(current)
            current = ""

        if len(sentence) <= MAX_CHUNK_SIZE:
            current = sentence
            continue

        words = sentence.split()

        for word in words:
            if len(word) > MAX_CHUNK_SIZE:
                if current:
                    chunks.append(current)
                    current = ""

                for start in range(0, len(word), MAX_CHUNK_SIZE):
                    chunks.append(word[start:start + MAX_CHUNK_SIZE])

                continue

            candidate = f"{current} {word}".strip()

            if len(candidate) <= MAX_CHUNK_SIZE:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = word

    if current:
        chunks.append(current)

    return chunks


async def process_text_to_speech(
    text: str,
    output_dir: Path,
) -> list[Path]:
    if not text or not text.strip():
        raise ValueError("TTS üçün mətn boşdur.")

    chunks = split_text(text)

    output_dir.mkdir(parents=True, exist_ok=True)

    work_dir = output_dir / f"tts_{uuid4().hex}"
    work_dir.mkdir(parents=True, exist_ok=True)

    audio_files: list[Path] = []

    try:
        for index, chunk in enumerate(chunks):
            audio_path = work_dir / f"part_{index}.mp3"

            await generate_speech(chunk, audio_path)

            if not audio_path.exists() or audio_path.stat().st_size == 0:
                raise RuntimeError(
                    f"TTS audio hissəsi yaradılmadı: {index}"
                )

            audio_files.append(audio_path)

        return audio_files

    except Exception:
        logger.exception("TTS audio generation failed.")
        shutil.rmtree(work_dir, ignore_errors=True)
        raise
