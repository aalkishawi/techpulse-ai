"""
Content Extraction Pipeline.
Extracts text and structured content from all supported input types:
PDF, DOCX, images, audio, video, and URLs.
"""
from __future__ import annotations

import base64
import io
import logging
import mimetypes
import tempfile
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class ContentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    URL = "url"
    TEXT = "text"


@dataclass
class ExtractedContent:
    """Normalized output from any extraction pipeline."""
    text: str
    content_type: ContentType
    title: str = ""
    language: str = "en"
    images: list[dict[str, Any]] = field(default_factory=list)  # base64 encoded images found in content
    metadata: dict[str, Any] = field(default_factory=dict)
    source_url: str = ""
    word_count: int = 0
    duration_seconds: float = 0  # for audio/video

    def __post_init__(self):
        if not self.word_count and self.text:
            self.word_count = len(self.text.split())


class ContentExtractor:
    """Unified content extraction service. Routes to appropriate extractor based on input type."""

    async def extract_from_file(self, file_path: str, content_type: ContentType) -> ExtractedContent:
        """Extract content from an uploaded file."""
        extractors = {
            ContentType.PDF: self._extract_pdf,
            ContentType.DOCX: self._extract_docx,
            ContentType.IMAGE: self._extract_image,
            ContentType.AUDIO: self._extract_audio,
            ContentType.VIDEO: self._extract_video,
            ContentType.TEXT: self._extract_text,
        }
        extractor = extractors.get(content_type)
        if not extractor:
            raise ValueError(f"Unsupported content type: {content_type}")
        return await extractor(file_path)

    async def extract_from_url(self, url: str) -> ExtractedContent:
        """Extract content from a URL (article, page, etc.)."""
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=30.0,
            headers={"User-Agent": "TechPulse-AI/1.0 (content-analyzer)"},
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

        content_type_header = response.headers.get("content-type", "")

        # Route based on response content type
        if "application/pdf" in content_type_header:
            return await self._extract_pdf_from_bytes(response.content, url)
        if any(img_type in content_type_header for img_type in ["image/png", "image/jpeg", "image/webp"]):
            return await self._extract_image_from_bytes(response.content, url)

        # Default: HTML page extraction
        return await self._extract_html(response.text, url)

    async def _extract_pdf(self, file_path: str) -> ExtractedContent:
        """Extract text and images from PDF using PyMuPDF."""
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
        text_parts = []
        images = []

        for page_num, page in enumerate(doc):
            text_parts.append(page.get_text())

            # Extract images from first few pages for vision analysis
            if page_num < 5:
                for img_index, img in enumerate(page.get_images(full=True)):
                    if img_index >= 3:  # Limit images per page
                        break
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    if base_image and base_image["image"]:
                        img_b64 = base64.b64encode(base_image["image"]).decode()
                        images.append({
                            "data": img_b64,
                            "media_type": f"image/{base_image['ext']}",
                            "page": page_num + 1,
                        })

        full_text = "\n\n".join(text_parts)
        title = doc.metadata.get("title", "") or Path(file_path).stem

        doc.close()
        return ExtractedContent(
            text=full_text,
            content_type=ContentType.PDF,
            title=title,
            images=images,
            metadata={"pages": len(text_parts), "source_file": Path(file_path).name},
        )

    async def _extract_pdf_from_bytes(self, data: bytes, url: str) -> ExtractedContent:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(data)
            tmp.flush()
            result = await self._extract_pdf(tmp.name)
            result.source_url = url
            return result

    async def _extract_docx(self, file_path: str) -> ExtractedContent:
        """Extract text from DOCX using python-docx."""
        from docx import Document

        doc = Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        full_text = "\n\n".join(paragraphs)

        # Extract tables
        table_texts = []
        for table in doc.tables:
            rows = []
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                rows.append(" | ".join(cells))
            table_texts.append("\n".join(rows))

        if table_texts:
            full_text += "\n\n--- Tables ---\n\n" + "\n\n".join(table_texts)

        title = doc.core_properties.title or Path(file_path).stem

        return ExtractedContent(
            text=full_text,
            content_type=ContentType.DOCX,
            title=title,
            metadata={"paragraphs": len(paragraphs), "tables": len(doc.tables)},
        )

    async def _extract_image(self, file_path: str) -> ExtractedContent:
        """Prepare image for vision analysis."""
        with open(file_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode()

        mime_type = mimetypes.guess_type(file_path)[0] or "image/png"

        return ExtractedContent(
            text="[Image content — requires vision analysis]",
            content_type=ContentType.IMAGE,
            title=Path(file_path).stem,
            images=[{"data": image_data, "media_type": mime_type}],
            metadata={"requires_vision": True},
        )

    async def _extract_image_from_bytes(self, data: bytes, url: str) -> ExtractedContent:
        image_data = base64.b64encode(data).decode()
        mime_type = mimetypes.guess_type(url)[0] or "image/png"
        return ExtractedContent(
            text="[Image content — requires vision analysis]",
            content_type=ContentType.IMAGE,
            source_url=url,
            images=[{"data": image_data, "media_type": mime_type}],
            metadata={"requires_vision": True},
        )

    async def _extract_audio(self, file_path: str) -> ExtractedContent:
        """Transcribe audio using faster-whisper."""
        transcript, duration = await self._transcribe(file_path)
        return ExtractedContent(
            text=transcript,
            content_type=ContentType.AUDIO,
            title=Path(file_path).stem,
            duration_seconds=duration,
            metadata={"transcribed": True},
        )

    async def _extract_video(self, file_path: str) -> ExtractedContent:
        """Extract audio track from video, then transcribe. Also extract key frames."""
        import subprocess

        # Extract audio with ffmpeg
        audio_path = file_path + ".wav"
        try:
            subprocess.run(
                ["ffmpeg", "-i", file_path, "-vn", "-acodec", "pcm_s16le",
                 "-ar", "16000", "-ac", "1", audio_path, "-y"],
                capture_output=True, check=True, timeout=300,
            )
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            logger.warning(f"ffmpeg audio extraction failed: {e}")
            return ExtractedContent(
                text="[Video content — audio extraction failed. Requires ffmpeg.]",
                content_type=ContentType.VIDEO,
                title=Path(file_path).stem,
                metadata={"error": str(e)},
            )

        # Transcribe the audio
        transcript, duration = await self._transcribe(audio_path)

        # Extract a few key frames for vision analysis
        images = await self._extract_keyframes(file_path)

        # Clean up temp audio
        Path(audio_path).unlink(missing_ok=True)

        return ExtractedContent(
            text=transcript,
            content_type=ContentType.VIDEO,
            title=Path(file_path).stem,
            images=images,
            duration_seconds=duration,
            metadata={"transcribed": True, "keyframes": len(images)},
        )

    async def _extract_text(self, file_path: str) -> ExtractedContent:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        return ExtractedContent(
            text=text,
            content_type=ContentType.TEXT,
            title=Path(file_path).stem,
        )

    async def _extract_html(self, html: str, url: str) -> ExtractedContent:
        """Extract article content from HTML using readability heuristics."""
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")

        # Remove script, style, nav, footer elements
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "iframe"]):
            tag.decompose()

        title = ""
        title_tag = soup.find("title")
        if title_tag:
            title = title_tag.get_text(strip=True)

        # Try to find main article content
        article = soup.find("article") or soup.find("main") or soup.find("body")
        if article:
            text = article.get_text(separator="\n", strip=True)
        else:
            text = soup.get_text(separator="\n", strip=True)

        # Clean up excessive whitespace
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        text = "\n".join(lines)

        # Extract og:image or main images
        images = []
        og_image = soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            images.append({"url": og_image["content"], "type": "og_image"})

        return ExtractedContent(
            text=text,
            content_type=ContentType.URL,
            title=title,
            source_url=url,
            images=images,
            metadata={
                "og_description": (soup.find("meta", property="og:description") or {}).get("content", ""),
            },
        )

    async def _transcribe(self, audio_path: str) -> tuple[str, float]:
        """Transcribe audio using faster-whisper."""
        try:
            from faster_whisper import WhisperModel

            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments, info = model.transcribe(audio_path, beam_size=5)
            texts = [segment.text for segment in segments]
            transcript = " ".join(texts)
            duration = info.duration
            return transcript, duration
        except ImportError:
            logger.warning("faster-whisper not installed, using placeholder")
            return "[Transcription requires faster-whisper package]", 0.0
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return f"[Transcription failed: {e}]", 0.0

    async def _extract_keyframes(self, video_path: str, num_frames: int = 4) -> list[dict[str, Any]]:
        """Extract evenly-spaced keyframes from video for visual analysis."""
        import subprocess

        images = []
        try:
            # Get video duration
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", video_path],
                capture_output=True, text=True, timeout=30,
            )
            duration = float(result.stdout.strip())

            for i in range(num_frames):
                timestamp = (duration / (num_frames + 1)) * (i + 1)
                with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
                    subprocess.run(
                        ["ffmpeg", "-ss", str(timestamp), "-i", video_path,
                         "-vframes", "1", "-q:v", "2", tmp.name, "-y"],
                        capture_output=True, check=True, timeout=30,
                    )
                    with open(tmp.name, "rb") as f:
                        img_data = base64.b64encode(f.read()).decode()
                    images.append({
                        "data": img_data,
                        "media_type": "image/jpeg",
                        "timestamp": timestamp,
                    })
                    Path(tmp.name).unlink(missing_ok=True)
        except Exception as e:
            logger.warning(f"Keyframe extraction failed: {e}")

        return images


def detect_content_type(filename: str) -> ContentType:
    """Detect content type from file extension."""
    ext = Path(filename).suffix.lower()
    type_map = {
        ".pdf": ContentType.PDF,
        ".docx": ContentType.DOCX,
        ".doc": ContentType.DOCX,
        ".png": ContentType.IMAGE,
        ".jpg": ContentType.IMAGE,
        ".jpeg": ContentType.IMAGE,
        ".gif": ContentType.IMAGE,
        ".webp": ContentType.IMAGE,
        ".bmp": ContentType.IMAGE,
        ".mp3": ContentType.AUDIO,
        ".wav": ContentType.AUDIO,
        ".m4a": ContentType.AUDIO,
        ".ogg": ContentType.AUDIO,
        ".flac": ContentType.AUDIO,
        ".mp4": ContentType.VIDEO,
        ".avi": ContentType.VIDEO,
        ".mov": ContentType.VIDEO,
        ".mkv": ContentType.VIDEO,
        ".webm": ContentType.VIDEO,
        ".txt": ContentType.TEXT,
        ".md": ContentType.TEXT,
        ".rst": ContentType.TEXT,
    }
    return type_map.get(ext, ContentType.TEXT)
