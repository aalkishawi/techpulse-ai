"""Intelligence-item schemas — the core breakthrough items."""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class IntelligenceStatus(str, Enum):
    NEW = "new"
    ANALYZED = "analyzed"
    PUBLISHED = "published"
    ARCHIVED = "archived"
    DISMISSED = "dismissed"


class IntelligenceCategory(str, Enum):
    AI_ML = "ai_ml"
    QUANTUM = "quantum"
    BIOTECH = "biotech"
    ENERGY = "energy"
    SPACE = "space"
    MATERIALS = "materials"
    ROBOTICS = "robotics"
    COMPUTING = "computing"
    OTHER = "other"


class IntelligenceFilterParams(BaseModel):
    """Query-string filters for the intelligence list endpoint."""

    # Pagination
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    # Sorting
    sort_by: str = Field(
        default="created_at",
        pattern="^(created_at|overall_score|title|category|status)$",
    )
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")

    # Filters
    min_score: float | None = Field(default=None, ge=0, le=100)
    max_score: float | None = Field(default=None, ge=0, le=100)
    category: IntelligenceCategory | None = None
    status: IntelligenceStatus | None = None
    source_id: UUID | None = None
    date_from: date | None = None
    date_to: date | None = None
    search: str | None = Field(default=None, max_length=255, description="Full-text search query")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class IntelligenceItemResponse(BaseModel):
    """Full representation of a single intelligence item."""

    id: UUID
    tenant_id: UUID
    source_id: UUID | None
    title: str
    summary: str | None
    url: str | None
    category: str
    overall_score: float
    status: str
    raw_content: str | None = None
    metadata: dict | None = None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IntelligenceListResponse(BaseModel):
    """Paginated list of intelligence items."""

    items: list[IntelligenceItemResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
