"""Core intelligence item model."""

import enum
import uuid
from typing import TYPE_CHECKING, Optional

from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, Enum, Float, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .alert import Alert
    from .analysis import Analysis
    from .content_output import ContentOutput
    from .source import Source
    from .tenant import Tenant


class ContentType(str, enum.Enum):
    """Type of intelligence content."""

    ARTICLE = "article"
    PAPER = "paper"
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    REPORT = "report"


class IntelligenceStatus(str, enum.Enum):
    """Processing status of an intelligence item."""

    PENDING = "pending"
    ANALYZING = "analyzing"
    ANALYZED = "analyzed"
    GENERATING = "generating"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class IntelligenceItem(Base):
    """Core model representing a piece of technology intelligence."""

    __tablename__ = "intelligence_items"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    source_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sources.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    raw_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    extracted_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    content_type: Mapped[ContentType] = mapped_column(
        Enum(ContentType, name="content_type", create_constraint=True, native_enum=True),
        nullable=False,
        default=ContentType.ARTICLE,
    )
    language: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, default="en")

    # Scoring
    novelty_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    significance_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    hype_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    commercial_impact_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    overall_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True, index=True)

    # Classification
    category: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    tags: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True, default=list)
    region: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_breakthrough: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    duplicate_group_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    # Status & metadata
    status: Mapped[IntelligenceStatus] = mapped_column(
        Enum(IntelligenceStatus, name="intelligence_status", create_constraint=True, native_enum=True),
        nullable=False,
        default=IntelligenceStatus.PENDING,
        index=True,
    )
    metadata_: Mapped[Optional[dict]] = mapped_column(
        "metadata", JSONB, nullable=True, default=dict
    )

    # Vector embedding for semantic search
    embedding: Mapped[Optional[list[float]]] = mapped_column(
        Vector(1536), nullable=True
    )

    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="intelligence_items")
    source: Mapped[Optional["Source"]] = relationship("Source", back_populates="intelligence_items")
    analyses: Mapped[list["Analysis"]] = relationship("Analysis", back_populates="item", cascade="all, delete-orphan")
    content_outputs: Mapped[list["ContentOutput"]] = relationship("ContentOutput", back_populates="item", cascade="all, delete-orphan")
    alerts: Mapped[list["Alert"]] = relationship("Alert", back_populates="item")

    __table_args__ = (
        Index("ix_intelligence_items_novelty_score", "novelty_score"),
        Index("ix_intelligence_items_significance_score", "significance_score"),
        Index("ix_intelligence_items_commercial_impact_score", "commercial_impact_score"),
        Index("ix_intelligence_items_duplicate_group", "duplicate_group_id"),
    )
