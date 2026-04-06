"""Tenant (organisation) schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TenantCreate(BaseModel):
    """Payload for creating a new tenant."""

    name: str = Field(min_length=1, max_length=255)
    slug: str | None = Field(
        default=None,
        max_length=63,
        pattern="^[a-z0-9]+(?:-[a-z0-9]+)*$",
        description="URL-safe slug; auto-generated from name if omitted.",
    )
    plan: str = Field(default="free", pattern="^(free|pro|enterprise)$")


class TenantUpdate(BaseModel):
    """Partial tenant update."""

    name: str | None = Field(default=None, max_length=255)
    plan: str | None = Field(default=None, pattern="^(free|pro|enterprise)$")
    is_active: bool | None = None


class TenantResponse(BaseModel):
    """Public representation of a tenant."""

    id: UUID
    name: str
    slug: str
    plan: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
