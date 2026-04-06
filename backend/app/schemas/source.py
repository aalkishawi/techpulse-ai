"""Data-source schemas (RSS feeds, APIs, websites, etc.)."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SourceCreate(BaseModel):
    """Register a new intelligence source."""

    name: str = Field(min_length=1, max_length=255)
    source_type: str = Field(
        description="Type of source",
        pattern="^(rss|api|website|arxiv|twitter|reddit|custom)$",
    )
    url: HttpUrl
    schedule_cron: str | None = Field(
        default=None,
        max_length=64,
        description="Cron expression for polling schedule.",
    )
    config: dict | None = Field(
        default=None,
        description="Source-specific configuration (headers, auth, selectors, etc.).",
    )
    is_active: bool = True


class SourceUpdate(BaseModel):
    """Partial source update."""

    name: str | None = Field(default=None, max_length=255)
    url: HttpUrl | None = None
    schedule_cron: str | None = None
    config: dict | None = None
    is_active: bool | None = None


class SourceResponse(BaseModel):
    """Public representation of a source."""

    id: UUID
    tenant_id: UUID
    name: str
    source_type: str
    url: str
    schedule_cron: str | None
    config: dict | None
    is_active: bool
    last_fetched_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SourceListResponse(BaseModel):
    """Paginated list of sources."""

    items: list[SourceResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
