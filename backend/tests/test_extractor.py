"""Tests for the content extraction pipeline."""
from __future__ import annotations

import os
import tempfile
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.ingestion.extractor import (
    ContentExtractor,
    ContentType,
    ExtractedContent,
    detect_content_type,
)


# ---------- detect_content_type ----------


@pytest.mark.asyncio
async def test_detect_content_type_pdf():
    assert detect_content_type("paper.pdf") == ContentType.PDF


@pytest.mark.asyncio
async def test_detect_content_type_docx():
    assert detect_content_type("report.docx") == ContentType.DOCX
    assert detect_content_type("legacy.doc") == ContentType.DOCX


@pytest.mark.asyncio
async def test_detect_content_type_image():
    for ext in ("photo.png", "pic.jpg", "img.jpeg", "anim.gif", "pic.webp", "img.bmp"):
        assert detect_content_type(ext) == ContentType.IMAGE, f"Failed for {ext}"


@pytest.mark.asyncio
async def test_detect_content_type_audio():
    for ext in ("song.mp3", "clip.wav", "voice.m4a", "track.ogg", "lossless.flac"):
        assert detect_content_type(ext) == ContentType.AUDIO, f"Failed for {ext}"


@pytest.mark.asyncio
async def test_detect_content_type_video():
    for ext in ("vid.mp4", "movie.avi", "clip.mov", "film.mkv", "stream.webm"):
        assert detect_content_type(ext) == ContentType.VIDEO, f"Failed for {ext}"


# ---------- Text extraction ----------


@pytest.mark.asyncio
async def test_extract_text_file():
    """Extracting a plain text file should return its full contents."""
    content = "This is a test document.\nLine two."
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(content)
        f.flush()
        path = f.name

    try:
        extractor = ContentExtractor()
        result = await extractor.extract_from_file(path, ContentType.TEXT)
        assert result.text == content
        assert result.content_type == ContentType.TEXT
        assert result.word_count > 0
    finally:
        os.unlink(path)


# ---------- HTML / URL extraction ----------


@pytest.mark.asyncio
async def test_extract_html_from_url():
    """extract_from_url with HTML content should parse and return text."""
    html = """
    <html>
    <head><title>Test Article</title></head>
    <body>
        <nav>Navigation links</nav>
        <article>
            <h1>Big Discovery</h1>
            <p>Researchers found something amazing.</p>
        </article>
        <footer>Footer text</footer>
    </body>
    </html>
    """
    mock_response = MagicMock()
    mock_response.text = html
    mock_response.content = html.encode()
    mock_response.headers = {"content-type": "text/html; charset=utf-8"}
    mock_response.raise_for_status = MagicMock()

    mock_client_instance = AsyncMock()
    mock_client_instance.get = AsyncMock(return_value=mock_response)
    mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_client_instance.__aexit__ = AsyncMock(return_value=False)

    with patch("app.services.ingestion.extractor.httpx.AsyncClient", return_value=mock_client_instance):
        extractor = ContentExtractor()
        result = await extractor.extract_from_url("https://example.com/article")

    assert result.content_type == ContentType.URL
    assert "Big Discovery" in result.text
    assert "Researchers found something amazing" in result.text
    assert result.title == "Test Article"


@pytest.mark.asyncio
async def test_html_extraction_removes_scripts():
    """Scripts, styles, nav, and footer should be stripped from HTML extraction."""
    html = """
    <html>
    <head><title>Clean Page</title></head>
    <body>
        <script>alert('xss')</script>
        <style>.hidden { display:none; }</style>
        <nav>Top Menu</nav>
        <article><p>Real content here.</p></article>
        <footer>Bottom info</footer>
        <iframe src="ad.html"></iframe>
    </body>
    </html>
    """
    mock_response = MagicMock()
    mock_response.text = html
    mock_response.content = html.encode()
    mock_response.headers = {"content-type": "text/html"}
    mock_response.raise_for_status = MagicMock()

    mock_client_instance = AsyncMock()
    mock_client_instance.get = AsyncMock(return_value=mock_response)
    mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
    mock_client_instance.__aexit__ = AsyncMock(return_value=False)

    with patch("app.services.ingestion.extractor.httpx.AsyncClient", return_value=mock_client_instance):
        extractor = ContentExtractor()
        result = await extractor.extract_from_url("https://example.com/page")

    assert "alert" not in result.text
    assert "display:none" not in result.text
    assert "Top Menu" not in result.text
    assert "Bottom info" not in result.text
    assert "Real content here" in result.text
