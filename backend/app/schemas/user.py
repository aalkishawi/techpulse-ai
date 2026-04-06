"""User-related schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Admin-initiated user creation inside a tenant."""

    email: EmailStr
    full_name: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="member", pattern="^(admin|member|viewer)$")


class UserUpdate(BaseModel):
    """Partial update — only supplied fields are changed."""

    full_name: str | None = Field(default=None, max_length=255)
    role: str | None = Field(default=None, pattern="^(admin|member|viewer)$")
    is_active: bool | None = None


class UserResponse(BaseModel):
    """Public representation of a user."""

    id: UUID
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    tenant_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """Paginated list of users."""

    items: list[UserResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
