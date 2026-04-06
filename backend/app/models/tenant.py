"""Tenant model for multi-tenancy."""

import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .alert import Alert
    from .analysis import Analysis
    from .audit_log import AuditLog
    from .brand_profile import BrandProfile
    from .content_output import ContentOutput
    from .intelligence_item import IntelligenceItem
    from .job import Job
    from .source import Source
    from .user import User
    from .video_package import VideoPackage
    from .watchlist import Watchlist


class Tenant(Base):
    """Tenant model representing an organization in the platform."""

    __tablename__ = "tenants"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    logo_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    settings: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True, default=dict)
    plan: Mapped[str] = mapped_column(String(50), nullable=False, default="free")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Relationships
    users: Mapped[list["User"]] = relationship("User", back_populates="tenant", cascade="all, delete-orphan")
    sources: Mapped[list["Source"]] = relationship("Source", back_populates="tenant", cascade="all, delete-orphan")
    watchlists: Mapped[list["Watchlist"]] = relationship("Watchlist", back_populates="tenant", cascade="all, delete-orphan")
    intelligence_items: Mapped[list["IntelligenceItem"]] = relationship("IntelligenceItem", back_populates="tenant", cascade="all, delete-orphan")
    analyses: Mapped[list["Analysis"]] = relationship("Analysis", back_populates="tenant", cascade="all, delete-orphan")
    content_outputs: Mapped[list["ContentOutput"]] = relationship("ContentOutput", back_populates="tenant", cascade="all, delete-orphan")
    video_packages: Mapped[list["VideoPackage"]] = relationship("VideoPackage", back_populates="tenant", cascade="all, delete-orphan")
    brand_profiles: Mapped[list["BrandProfile"]] = relationship("BrandProfile", back_populates="tenant", cascade="all, delete-orphan")
    alerts: Mapped[list["Alert"]] = relationship("Alert", back_populates="tenant", cascade="all, delete-orphan")
    audit_logs: Mapped[list["AuditLog"]] = relationship("AuditLog", back_populates="tenant", cascade="all, delete-orphan")
    jobs: Mapped[list["Job"]] = relationship("Job", back_populates="tenant", cascade="all, delete-orphan")
