from pathlib import Path

from app.voice import tts_service


def test_tts_text_cleanup_removes_markdown_urls_and_code_blocks():
    text = "# Salam **dünya** https://example.com\n```python\nprint('x')\n```"
    assert tts_service.clean_text_for_speech(text) == "Salam dünya"


def test_split_text_keeps_chunks_within_existing_limit():
    chunks = tts_service.split_text(("Salam dünya. " * 600).strip())
    assert len(chunks) > 1
    assert all(len(chunk) <= tts_service.MAX_CHUNK_SIZE for chunk in chunks)


async def test_tts_writes_ogg_parts(tmp_path: Path, monkeypatch):
    async def fake_generate(text, output_path):
        output_path.write_bytes(b"opus")

    monkeypatch.setattr(tts_service, "generate_speech", fake_generate)
    files = await tts_service.process_text_to_speech("Salam.", tmp_path)
    assert len(files) == 1
    assert files[0].suffix == ".ogg"
