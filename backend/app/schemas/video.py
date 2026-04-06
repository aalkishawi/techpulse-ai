"""Video-package schemas."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class VideoStatus(str, Enum):
    PENDING = "pending"
    RENDERING = "rendering"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoRenderRequest(BaseModel):
    """Request to render a video package from generated content."""

    resolution: str = Field(default="1080p", pattern="^(720p|1080p|4k)$")
    format: str = Field(default="mp4", pattern="^(mp4|webm)$")
    include_captions: bool = True
    voice_id: str | None = Field(
        default=None,
        description="TTS voice identifier. Uses default if omitted.",
    )
    background_music: bool = False


class VideoPackageResponse(BaseModel):
    """Status / result of a video render job."""

    id: UUID
    content_id: UUID
    tenant_id: UUID
    status: str
    resolution: str | None
    format: str | None
    duration_seconds: float | None
    file_url: str | None
    thumbnail_url: str | None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
