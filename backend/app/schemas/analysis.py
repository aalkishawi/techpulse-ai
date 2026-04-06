"""Analysis schemas — LLM-generated analyses of intelligence items."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AnalysisResponse(BaseModel):
    """Single analysis record attached to an intelligence item."""

    id: UUID
    intelligence_item_id: UUID
    analysis_type: str = Field(description="e.g. summary, impact, technical_deep_dive")
    content: str
    model_used: str
    confidence_score: float | None = Field(default=None, ge=0, le=1)
    metadata: dict | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AnalysisListResponse(BaseModel):
    """List of analyses for an intelligence item."""

    items: list[AnalysisResponse]
    total: int
