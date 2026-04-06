"""Watchlist schemas — curated lists of topics / keywords to track."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class WatchlistCreate(BaseModel):
    """Create a new watchlist."""

    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1024)
    keywords: list[str] = Field(
        default_factory=list,
        description="Keywords or phrases to monitor.",
    )
    categories: list[str] = Field(
        default_factory=list,
        description="Technology categories to filter on.",
    )
    is_active: bool = True


class WatchlistUpdate(BaseModel):
    """Partial watchlist update."""

    name: str | None = Field(default=None, max_length=255)
    description: str | None = None
    keywords: list[str] | None = None
    categories: list[str] | None = None
    is_active: bool | None = None


class WatchlistResponse(BaseModel):
    """Public representation of a watchlist."""

    id: UUID
    tenant_id: UUID
    name: str
    description: str | None
    keywords: list[str]
    categories: list[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
