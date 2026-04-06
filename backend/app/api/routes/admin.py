"""Admin routes — tenants, users, platform stats, audit log."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_active_admin, get_db
from app.schemas.tenant import TenantResponse
from app.schemas.user import UserListResponse, UserResponse

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(get_current_active_admin)])


@router.get("/tenants", summary="List all tenants")
async def list_tenants(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_active_admin),
):
    """Return a paginated list of all tenants (super-admin only)."""
    from app.models.tenant import Tenant  # type: ignore[import-untyped]

    base_q = select(Tenant)

    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    result = await db.execute(
        base_q.order_by(Tenant.created_at.desc()).offset(offset).limit(page_size)
    )
    tenants = result.scalars().all()

    return {
        "items": [TenantResponse.model_validate(t) for t in tenants],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if total else 0,
    }


@router.get("/users", response_model=UserListResponse, summary="List all users")
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    tenant_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_active_admin),
) -> UserListResponse:
    """Return a paginated list of users, optionally filtered by tenant."""
    from app.models.user import User  # type: ignore[import-untyped]

    conditions = []
    if tenant_id:
        conditions.append(User.tenant_id == tenant_id)

    from sqlalchemy import and_

    base_q = select(User).where(and_(*conditions)) if conditions else select(User)

    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    result = await db.execute(
        base_q.order_by(User.created_at.desc()).offset(offset).limit(page_size)
    )
    users = result.scalars().all()

    return UserListResponse(
        items=[UserResponse.model_validate(u) for u in users],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/stats", summary="Platform statistics")
async def platform_stats(
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_active_admin),
) -> dict:
    """Return high-level platform statistics."""
    from app.models.tenant import Tenant  # type: ignore[import-untyped]
    from app.models.user import User  # type: ignore[import-untyped]
    from app.models.intelligence_item import IntelligenceItem  # type: ignore[import-untyped]

    tenant_count = (await db.execute(select(func.count(Tenant.id)))).scalar() or 0
    user_count = (await db.execute(select(func.count(User.id)))).scalar() or 0
    item_count = (await db.execute(select(func.count(IntelligenceItem.id)))).scalar() or 0

    return {
        "total_tenants": tenant_count,
        "total_users": user_count,
        "total_intelligence_items": item_count,
    }


@router.get("/audit-log", summary="View audit log")
async def audit_log(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    admin=Depends(get_current_active_admin),
) -> dict:
    """Return a paginated audit log of platform actions.

    TODO: Implement full audit-log model and population.
    """
    # TODO: Replace with real AuditLog model query
    # from app.models.audit_log import AuditLog
    # base_q = select(AuditLog).order_by(AuditLog.created_at.desc())
    # ...

    return {
        "items": [],
        "total": 0,
        "page": page,
        "page_size": page_size,
        "total_pages": 0,
    }
