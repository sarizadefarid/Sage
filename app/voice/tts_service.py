
import logging
import re
import shutil
from pathlib import Path
from uuid import uuid4

from app.voice.tts_client import generate_speech

logger = logging.getLogger(__name__)

MAX_CHUNK_SIZE = 3500


def clean_text_for_speech(text: str) -> str:
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"!\[([^]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^]]+)\]\((https?://[^)]+)\)", r"\1", text)
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*_]{3,}\s*$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*>\s?", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+[.)]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_~]", "", text)
    text = re.sub(r"[^\w\s.,!?;:()'’\"–—…-]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def split_text(text: str) -> list[str]:
    text = clean_text_for_speech(text)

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
            audio_path = work_dir / f"part_{index}.ogg"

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
