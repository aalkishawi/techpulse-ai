"""Alert model for notifications."""

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .intelligence_item import IntelligenceItem
    from .tenant import Tenant


class AlertType(str, enum.Enum):
    """Type of alert."""

    BREAKTHROUGH = "breakthrough"
    DIGEST = "digest"
    SYSTEM = "system"
    CUSTOM = "custom"


class AlertSeverity(str, enum.Enum):
    """Severity level of an alert."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Alert(Base):
    """Model for system and intelligence alerts."""

    __tablename__ = "alerts"

    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    item_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("intelligence_items.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    alert_type: Mapped[AlertType] = mapped_column(
        Enum(AlertType, name="alert_type", create_constraint=True, native_enum=True),
        nullable=False,
    )
    severity: Mapped[AlertSeverity] = mapped_column(
        Enum(AlertSeverity, name="alert_severity", create_constraint=True, native_enum=True),
        nullable=False,
        default=AlertSeverity.MEDIUM,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    sent_via: Mapped[Optional[list[str]]] = mapped_column(
        ARRAY(String), nullable=True, default=list
    )
    sent_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="alerts")
    item: Mapped[Optional["IntelligenceItem"]] = relationship("IntelligenceItem", back_populates="alerts")
