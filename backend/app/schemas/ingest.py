"""Ingestion schemas — URL submission, file uploads, job tracking."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class IngestJobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class URLSubmitRequest(BaseModel):
    """Submit a URL for ingestion."""

    url: HttpUrl
    source_id: UUID | None = Field(
        default=None,
        description="Attach to an existing source. Created ad-hoc if omitted.",
    )
    tags: list[str] = Field(default_factory=list)


class FileUploadResponse(BaseModel):
    """Returned after a file is accepted for processing."""

    job_id: UUID
    filename: str
    file_size: int
    content_type: str
    status: str = IngestJobStatus.QUEUED


class IngestJobResponse(BaseModel):
    """Status of an ingestion job."""

    id: UUID
    tenant_id: UUID
    job_type: str = Field(description="url | file")
    status: str
    source_url: str | None
    filename: str | None
    intelligence_item_id: UUID | None = Field(
        default=None,
        description="Populated once the item has been created.",
    )
    error_message: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
