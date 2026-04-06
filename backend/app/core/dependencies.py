"""Common FastAPI dependencies shared across routers."""

from __future__ import annotations

import uuid
from typing import Any, AsyncGenerator

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_session
from app.core.security import Role, get_current_user, require_role


# ---------------------------------------------------------------------------
# Database session
# ---------------------------------------------------------------------------


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Convenience alias so routers use a consistent name."""
    async for session in get_async_session():
        yield session


# ---------------------------------------------------------------------------
# Tenant resolution
# ---------------------------------------------------------------------------


async def get_current_tenant(
    request: Request,
    current_user: Any = Depends(get_current_user),
) -> uuid.UUID:
    """Return the tenant_id for the current request.

    Priority:
    1. ``X-Tenant-Id`` header (only if user belongs to that tenant — checked
       by middleware or here).
    2. The tenant_id stored on the authenticated user.
    """
    header_tenant = request.headers.get("X-Tenant-Id")

    if header_tenant:
        try:
            requested = uuid.UUID(header_tenant)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid X-Tenant-Id header",
            ) from exc

        # Owners and admins may impersonate tenants they belong to.
        # For now we trust the JWT tenant_id — extend with a membership
        # check when multi-org support lands.
        if requested != current_user.tenant_id:
            user_role = Role(current_user.role)
            if not user_role.has_at_least(Role.ADMIN):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not authorised for the requested tenant",
                )
        return requested

    return current_user.tenant_id


# ---------------------------------------------------------------------------
# Pagination
# ---------------------------------------------------------------------------


class PaginationParams:
    """Reusable pagination dependency."""

    def __init__(self, skip: int = 0, limit: int = 50) -> None:
        if limit > 200:
            limit = 200
        self.skip = max(skip, 0)
        self.limit = max(limit, 1)


# ---------------------------------------------------------------------------
# Role shortcuts
# ---------------------------------------------------------------------------

require_owner = require_role(Role.OWNER)
require_admin = require_role(Role.ADMIN)
require_editor = require_role(Role.EDITOR)
require_viewer = require_role(Role.VIEWER)
