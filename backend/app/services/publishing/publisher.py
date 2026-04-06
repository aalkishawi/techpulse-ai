"""
Publishing Service.
Handles export and publishing of generated content to various channels.
Pluggable adapter pattern — add new channels without modifying core logic.
"""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class PublishChannel(str, Enum):
    WORDPRESS = "wordpress"
    LINKEDIN = "linkedin"
    EMAIL = "email"
    DOWNLOAD = "download"  # Generate downloadable file


@dataclass
class PublishResult:
    channel: PublishChannel
    success: bool
    published_url: str = ""
    published_at: datetime | None = None
    error: str = ""
    metadata: dict[str, Any] | None = None


class PublishAdapter(ABC):
    """Base class for publishing channel adapters."""

    @abstractmethod
    async def publish(
        self,
        title: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> PublishResult:
        ...

    @abstractmethod
    def channel(self) -> PublishChannel:
        ...


class WordPressAdapter(PublishAdapter):
    """Publish to WordPress via REST API."""

    def __init__(self, site_url: str, username: str, app_password: str):
        self.site_url = site_url.rstrip("/")
        self.username = username
        self.app_password = app_password

    def channel(self) -> PublishChannel:
        return PublishChannel.WORDPRESS

    async def publish(
        self,
        title: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> PublishResult:
        import httpx

        metadata = metadata or {}
        api_url = f"{self.site_url}/wp-json/wp/v2/posts"

        post_data = {
            "title": title,
            "content": content,
            "status": metadata.get("status", "draft"),  # draft or publish
            "categories": metadata.get("categories", []),
            "tags": metadata.get("tags", []),
        }

        if metadata.get("featured_image_id"):
            post_data["featured_media"] = metadata["featured_image_id"]

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    api_url,
                    json=post_data,
                    auth=(self.username, self.app_password),
                )
                response.raise_for_status()
                data = response.json()

                return PublishResult(
                    channel=PublishChannel.WORDPRESS,
                    success=True,
                    published_url=data.get("link", ""),
                    published_at=datetime.now(timezone.utc),
                    metadata={"post_id": data.get("id")},
                )
        except Exception as e:
            logger.error(f"WordPress publish failed: {e}")
            return PublishResult(
                channel=PublishChannel.WORDPRESS,
                success=False,
                error=str(e),
            )


class DownloadExporter(PublishAdapter):
    """Generate downloadable files (PDF, DOCX, MD)."""

    def channel(self) -> PublishChannel:
        return PublishChannel.DOWNLOAD

    async def publish(
        self,
        title: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> PublishResult:
        metadata = metadata or {}
        export_format = metadata.get("format", "markdown")

        if export_format == "markdown":
            return await self._export_markdown(title, content)
        if export_format == "pdf":
            return await self._export_pdf(title, content)
        return await self._export_markdown(title, content)

    async def _export_markdown(self, title: str, content: str) -> PublishResult:
        """Export as markdown file."""
        import tempfile
        from pathlib import Path

        filename = title.replace(" ", "_").replace("/", "-")[:50] + ".md"
        filepath = Path(tempfile.gettempdir()) / filename

        full_content = f"# {title}\n\n{content}"
        filepath.write_text(full_content, encoding="utf-8")

        return PublishResult(
            channel=PublishChannel.DOWNLOAD,
            success=True,
            published_url=str(filepath),
            published_at=datetime.now(timezone.utc),
            metadata={"format": "markdown", "filename": filename},
        )

    async def _export_pdf(self, title: str, content: str) -> PublishResult:
        """Export as PDF using markdown-to-PDF conversion."""
        # For MVP, generate markdown. Phase 2: Use weasyprint or reportlab for PDF
        return await self._export_markdown(title, content)


class PublishingService:
    """
    Coordinates publishing across multiple channels.
    Uses pluggable adapter pattern for extensibility.
    """

    def __init__(self):
        self._adapters: dict[PublishChannel, PublishAdapter] = {}
        # Always register the download exporter
        self.register_adapter(DownloadExporter())

    def register_adapter(self, adapter: PublishAdapter) -> None:
        self._adapters[adapter.channel()] = adapter

    async def publish(
        self,
        channel: PublishChannel,
        title: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> PublishResult:
        adapter = self._adapters.get(channel)
        if not adapter:
            return PublishResult(
                channel=channel,
                success=False,
                error=f"No adapter registered for channel: {channel}",
            )
        return await adapter.publish(title, content, metadata)

    async def publish_multi(
        self,
        channels: list[PublishChannel],
        title: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[PublishResult]:
        """Publish to multiple channels."""
        import asyncio
        tasks = [
            self.publish(ch, title, content, metadata)
            for ch in channels
        ]
        return await asyncio.gather(*tasks)
