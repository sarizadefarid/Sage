
import asyncio
import logging
import re
from pathlib import Path
from uuid import uuid4

from app.voice.tts_client import generate_speech

logger = logging.getLogger(__name__)

MAX_CHUNK_SIZE = 3500


def split_text(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    chunks = []
    current = ""

    for sentence in sentences:
        if len(sentence) > MAX_CHUNK_SIZE:
            if current:
                chunks.append(current)
                current = ""

            words = sentence.split()

            for word in words:
                if len(word) > MAX_CHUNK_SIZE:
                    raise ValueError("Tək söz TTS limitini keçir.")

                if current and len(current) + len(word) + 1 > MAX_CHUNK_SIZE:
                    chunks.append(current)
                    current = word
                else:
                    current = f"{current} {word}".strip()

            continue

        candidate = f"{current} {sentence}".strip()

        if len(candidate) > MAX_CHUNK_SIZE:
            if current:
                chunks.append(current)
            current = sentence
        else:
            current = candidate

    if current:
        chunks.append(current)

    return chunks


async def merge_audio_files(
    audio_files: list[Path],
    output_path: Path,
    work_dir: Path,
) -> None:
    concat_file = work_dir / "concat.txt"

    lines = [
        f"file '{audio_file.name}'"
        for audio_file in audio_files
    ]

    concat_file.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    process = await asyncio.create_subprocess_exec(
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c:a", "libopus",
        "-b:a", "64k",
        "-vbr", "on",
        "-application", "voip",
        "-f", "ogg",
        str(output_path),
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )

    _, stderr = await process.communicate()

    if process.returncode != 0:
        logger.error(
            "FFmpeg merge failed: %s",
            stderr.decode(errors="replace"),
        )
        raise RuntimeError("Audio faylları birləşdirilə bilmədi.")


async def process_text_to_speech(
    text: str,
    output_path: Path,
) -> Path:
    if not text.strip():
        raise ValueError("TTS üçün mətn boşdur.")

    chunks = split_text(text)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    work_dir = output_path.parent / f"tts_{uuid4().hex}"
    work_dir.mkdir(parents=True, exist_ok=True)

    try:
        audio_files = []

        for index, chunk in enumerate(chunks):
            chunk_path = work_dir / f"part_{index}.wav"

            await generate_speech(chunk, chunk_path)

            if not chunk_path.exists() or chunk_path.stat().st_size == 0:
                raise ValueError("TTS audio hissəsi yaradılmadı.")

            audio_files.append(chunk_path)

        await merge_audio_files(
            audio_files,
            output_path,
            work_dir,
        )

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise ValueError("Yekun audio faylı yaradılmadı.")

        return output_path

    finally:
        for file in work_dir.iterdir():
            file.unlink(missing_ok=True)

        work_dir.rmdir()
