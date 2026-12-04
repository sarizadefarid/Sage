import asyncio
import logging
from pathlib import Path

import yt_dlp

from app.core.deno_runtime import get_deno_path

logger = logging.getLogger(__name__)

MEDIA_DIR = Path("/tmp/sage_media")
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


async def extract_audio_from_youtube(url: str) -> str:
    output_template = str(MEDIA_DIR / "%(title)s.%(ext)s")

    options = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "noplaylist": True,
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

    return await asyncio.to_thread(download)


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
    return await convert_audio_to_mp3(audio_path)
