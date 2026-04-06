"""Content output model for generated content."""

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .brand_profile import BrandProfile
    from .intelligence_item import IntelligenceItem
    from .tenant import Tenant
    from .video_package import VideoPackage


class OutputType(str, enum.Enum):
    """Type of generated content output."""

    BLOG = "blog"
    LINKEDIN = "linkedin"
    EXECUTIVE_SUMMARY = "executive_summary"
    NEWSLETTER = "newsletter"
    VIDEO_PACKAGE = "video_package"
    RESEARCH_BRIEF = "research_brief"
    SOCIAL_SHORT = "social_short"


class OutputStatus(str, enum.Enum):
    """Status of the content output."""

    DRAFT = "draft"
    REVIEW = "review"
    APPROVED = "approved"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ContentOutput(Base):
    """Model for AI-generated content outputs."""

    __tablename__ = "content_outputs"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("intelligence_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    output_type: Mapped[OutputType] = mapped_column(
        Enum(OutputType, name="output_type", create_constraint=True, native_enum=True),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_: Mapped[Optional[dict]] = mapped_column(
        "metadata", JSONB, nullable=True, default=dict
    )
    tone: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    brand_profile_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("brand_profiles.id", ondelete="SET NULL"),
        nullable=True,
    )
    status: Mapped[OutputStatus] = mapped_column(
        Enum(OutputStatus, name="output_status", create_constraint=True, native_enum=True),
        nullable=False,
        default=OutputStatus.DRAFT,
        index=True,
    )
    published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    published_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="content_outputs")
    item: Mapped["IntelligenceItem"] = relationship("IntelligenceItem", back_populates="content_outputs")
    brand_profile: Mapped[Optional["BrandProfile"]] = relationship("BrandProfile", back_populates="content_outputs")
    video_package: Mapped[Optional["VideoPackage"]] = relationship(
        "VideoPackage", back_populates="content_output", uselist=False, cascade="all, delete-orphan"
    )
