"""Brand profile model for content customization."""

import enum
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .content_output import ContentOutput
    from .tenant import Tenant


class NarrationGender(str, enum.Enum):
    """Gender for narration voice."""

    MALE = "male"
    FEMALE = "female"
    NEUTRAL = "neutral"


class BrandProfile(Base):
    """Model for brand-specific content customization profiles."""

    __tablename__ = "brand_profiles"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    logo_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    colors: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True, default=dict)
    tone_presets: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True, default=dict)
    voice_style: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    narration_gender: Mapped[Optional[NarrationGender]] = mapped_column(
        Enum(NarrationGender, name="narration_gender", create_constraint=True, native_enum=True),
        nullable=True,
    )
    custom_instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="brand_profiles")
    content_outputs: Mapped[list["ContentOutput"]] = relationship("ContentOutput", back_populates="brand_profile")
