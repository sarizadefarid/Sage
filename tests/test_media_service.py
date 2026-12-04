from app.services import media_service


async def test_youtube_download_uses_unique_name_and_limits(monkeypatch):
    captured = {}

    class FakeYoutubeDL:
        def __init__(self, options):
            captured.update(options)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def extract_info(self, url, download):
            return {"title": "Video", "duration": 10}

        def prepare_filename(self, info):
            return "unique.webm"

    monkeypatch.setattr(media_service.yt_dlp, "YoutubeDL", FakeYoutubeDL)
    monkeypatch.setattr(media_service, "get_deno_path", lambda: "deno")

    result = await media_service.extract_audio_from_youtube("https://youtu.be/example")

    assert result == "unique.webm"
    assert "%(title)s" not in captured["outtmpl"]
    assert captured["max_filesize"] == 49 * 1024 * 1024
    assert captured["match_filter"]({"duration": 3601}, incomplete=False)
