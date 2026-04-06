"""Source model for monitored data sources."""

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .intelligence_item import IntelligenceItem
    from .tenant import Tenant


class SourceType(str, enum.Enum):
    """Type of monitored source."""

    RSS = "rss"
    WEBSITE = "website"
    YOUTUBE = "youtube"
    JOURNAL = "journal"
    API = "api"
    CUSTOM = "custom"


class Source(Base):
    """Model representing a monitored intelligence source."""

    __tablename__ = "sources"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[SourceType] = mapped_column(
        Enum(SourceType, name="source_type", create_constraint=True, native_enum=True),
        nullable=False,
    )
    url: Mapped[str] = mapped_column(Text, nullable=False)
    config: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    last_fetched_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    fetch_interval_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, default=60
    )

    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="sources")
    intelligence_items: Mapped[list["IntelligenceItem"]] = relationship(
        "IntelligenceItem", back_populates="source"
    )
