import asyncio
import logging
from pathlib import Path
from uuid import uuid4

import yt_dlp

from app.core.deno_runtime import get_deno_path

logger = logging.getLogger(__name__)

MEDIA_DIR = Path("/tmp/sage_media")
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


async def extract_audio_from_youtube(url: str) -> str:
    job_id = uuid4().hex
    output_template = str(MEDIA_DIR / f"{job_id}.%(ext)s")

    def duration_filter(info, *, incomplete):
        duration = info.get("duration")
        if duration and duration > 3600:
            return "Video 60 dəqiqə limitini keçir."

    options = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "noplaylist": True,
        "max_filesize": 49 * 1024 * 1024,
        "match_filter": duration_filter,
        "quiet": True,
        "js_runtimes": {
            "deno": {
                "path": get_deno_path(),
            }
        },
        "remote_components": ["ejs:github"],
    }

    def download() -> str:
        with yt_dlp.YoutubeDL(options) as ydl:
            logger.info("Starting YouTube download: %s", url)
            info = ydl.extract_info(url, download=True)
            logger.info(
                "YouTube download completed: %s | duration: %s",
                info.get("title"),
                info.get("duration"),
            )
            return ydl.prepare_filename(info)

    try:
        return await asyncio.to_thread(download)
    except Exception:
        for partial_file in MEDIA_DIR.glob(f"{job_id}.*"):
            partial_file.unlink(missing_ok=True)
        raise


async def convert_audio_to_mp3(audio_path: str) -> str:
    source = Path(audio_path)
    output_path = source.with_suffix(".mp3")

    process = await asyncio.create_subprocess_exec(
        "ffmpeg",
        "-y",
        "-i",
        str(source),
        "-vn",
        "-codec:a",
        "libmp3lame",
        "-q:a",
        "2",
        str(output_path),
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )

    _, stderr = await process.communicate()

    if process.returncode != 0:
        raise RuntimeError(
            f"FFmpeg conversion failed: {stderr.decode(errors='replace')}"
        )

    source.unlink(missing_ok=True)

    return str(output_path)


async def process_youtube_link(url: str) -> str:
    audio_path = await extract_audio_from_youtube(url)
    try:
        return await convert_audio_to_mp3(audio_path)
    except Exception:
        Path(audio_path).unlink(missing_ok=True)
        Path(audio_path).with_suffix(".mp3").unlink(missing_ok=True)
        raise
