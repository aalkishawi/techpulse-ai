"""Analysis model for AI-generated analyses."""

import enum
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .intelligence_item import IntelligenceItem
    from .tenant import Tenant


class AnalysisType(str, enum.Enum):
    """Type of analysis performed."""

    SUMMARY = "summary"
    TECHNICAL = "technical"
    BUSINESS = "business"
    STRATEGIC = "strategic"
    COMPARISON = "comparison"


class Analysis(Base):
    """Model storing AI-generated analyses of intelligence items."""

    __tablename__ = "analyses"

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
    analysis_type: Mapped[AnalysisType] = mapped_column(
        Enum(AnalysisType, name="analysis_type", create_constraint=True, native_enum=True),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    model_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    processing_time_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Relationships
    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="analyses")
    item: Mapped["IntelligenceItem"] = relationship("IntelligenceItem", back_populates="analyses")
