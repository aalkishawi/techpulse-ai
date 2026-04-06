"""Alert / notification schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AlertResponse(BaseModel):
    """Single alert / notification."""

    id: UUID
    tenant_id: UUID
    user_id: UUID | None
    alert_type: str = Field(description="e.g. breakthrough, watchlist_match, system")
    title: str
    message: str
    severity: str = Field(description="low | medium | high | critical")
    is_read: bool
    intelligence_item_id: UUID | None = None
    metadata: dict | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AlertListResponse(BaseModel):
    """Paginated list of alerts."""

    items: list[AlertResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    unread_count: int


class AlertMarkReadRequest(BaseModel):
    """Mark one or more alerts as read."""

    alert_ids: list[UUID] = Field(min_length=1, description="IDs of alerts to mark as read")
