"""Content-generation schemas — blog posts, social media, newsletters, etc."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class OutputType(str, Enum):
    BLOG_POST = "blog_post"
    TWITTER_THREAD = "twitter_thread"
    LINKEDIN_POST = "linkedin_post"
    NEWSLETTER = "newsletter"
    EXECUTIVE_SUMMARY = "executive_summary"
    PRESS_RELEASE = "press_release"
    VIDEO_SCRIPT = "video_script"


class ContentTone(str, Enum):
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    TECHNICAL = "technical"
    EXECUTIVE = "executive"
    EDUCATIONAL = "educational"


class ContentStatus(str, Enum):
    DRAFT = "draft"
    REVIEW = "review"
    APPROVED = "approved"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ContentGenerateRequest(BaseModel):
    """Request to generate content from an intelligence item."""

    item_id: UUID = Field(description="Intelligence item to base content on")
    output_types: list[OutputType] = Field(
        min_length=1,
        description="Types of content to generate.",
    )
    tone: ContentTone = ContentTone.PROFESSIONAL
    brand_profile_id: UUID | None = Field(
        default=None,
        description="Brand-voice profile to apply. Uses tenant default if omitted.",
    )
    additional_instructions: str | None = Field(default=None, max_length=2048)


class ContentOutputResponse(BaseModel):
    """Single generated content output."""

    id: UUID
    tenant_id: UUID
    intelligence_item_id: UUID
    output_type: str
    title: str
    body: str
    tone: str
    status: str
    brand_profile_id: UUID | None
    word_count: int | None
    metadata: dict | None = None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ContentOutputUpdate(BaseModel):
    """Edit a generated content piece before publishing."""

    title: str | None = Field(default=None, max_length=512)
    body: str | None = None
    tone: ContentTone | None = None
    status: ContentStatus | None = None


class ContentListResponse(BaseModel):
    """Paginated list of content outputs."""

    items: list[ContentOutputResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
