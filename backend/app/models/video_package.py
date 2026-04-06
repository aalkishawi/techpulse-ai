"""Video package model for video content details."""

import enum
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .content_output import ContentOutput
    from .tenant import Tenant


class RenderStatus(str, enum.Enum):
    """Video render status."""

    PENDING = "pending"
    RENDERING = "rendering"
    COMPLETED = "completed"
    FAILED = "failed"


class VideoPackage(Base):
    """Model for video package details linked to a content output."""

    __tablename__ = "video_packages"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content_output_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("content_outputs.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    script: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    storyboard: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    scene_descriptions: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    voiceover_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    video_title: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    seo_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[Optional[list[str]]] = mapped_column(ARRAY(String), nullable=True, default=list)
    thumbnail_prompts: Mapped[Optional[list[str]]] = mapped_column(
        ARRAY(String), nullable=True, default=list
    )
    render_status: Mapped[RenderStatus] = mapped_column(
        Enum(RenderStatus, name="render_status", create_constraint=True, native_enum=True),
        nullable=False,
        default=RenderStatus.PENDING,
        index=True,
    )
    render_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="video_packages")
    content_output: Mapped["ContentOutput"] = relationship("ContentOutput", back_populates="video_package")
