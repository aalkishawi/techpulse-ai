"""Watchlist CRUD routes — manage keyword/topic watchlists."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.schemas.common import MessageResponse
from app.schemas.watchlist import (
    WatchlistCreate,
    WatchlistResponse,
    WatchlistUpdate,
)

router = APIRouter(prefix="/watchlists", tags=["Watchlists"])


@router.get("", summary="List watchlists")
async def list_watchlists(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Return a paginated list of watchlists for the current tenant."""
    from app.models.watchlist import Watchlist  # type: ignore[import-untyped]

    base_q = select(Watchlist).where(Watchlist.tenant_id == tenant_id)

    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    result = await db.execute(
        base_q.order_by(Watchlist.created_at.desc()).offset(offset).limit(page_size)
    )
    items = result.scalars().all()

    return {
        "items": [WatchlistResponse.model_validate(w) for w in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if total else 0,
    }


@router.post(
    "",
    response_model=WatchlistResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a watchlist",
)
async def create_watchlist(
    body: WatchlistCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> WatchlistResponse:
    """Create a new keyword/topic watchlist."""
    from app.models.watchlist import Watchlist  # type: ignore[import-untyped]

    watchlist = Watchlist(
        tenant_id=tenant_id,
        name=body.name,
        description=body.description,
        keywords=body.keywords,
        categories=body.categories,
        is_active=body.is_active,
        created_by=current_user.id,
    )
    db.add(watchlist)
    await db.flush()

    return WatchlistResponse.model_validate(watchlist)


@router.get("/{watchlist_id}", response_model=WatchlistResponse, summary="Get a watchlist")
async def get_watchlist(
    watchlist_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> WatchlistResponse:
    """Return a single watchlist by ID."""
    from app.models.watchlist import Watchlist  # type: ignore[import-untyped]

    result = await db.execute(
        select(Watchlist).where(
            Watchlist.id == watchlist_id,
            Watchlist.tenant_id == tenant_id,
        )
    )
    watchlist = result.scalar_one_or_none()
    if watchlist is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Watchlist not found")

    return WatchlistResponse.model_validate(watchlist)


@router.put("/{watchlist_id}", response_model=WatchlistResponse, summary="Update a watchlist")
async def update_watchlist(
    watchlist_id: uuid.UUID,
    body: WatchlistUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> WatchlistResponse:
    """Update an existing watchlist."""
    from app.models.watchlist import Watchlist  # type: ignore[import-untyped]

    result = await db.execute(
        select(Watchlist).where(
            Watchlist.id == watchlist_id,
            Watchlist.tenant_id == tenant_id,
        )
    )
    watchlist = result.scalar_one_or_none()
    if watchlist is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Watchlist not found")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(watchlist, field, value)

    await db.flush()
    return WatchlistResponse.model_validate(watchlist)


@router.delete("/{watchlist_id}", response_model=MessageResponse, summary="Delete a watchlist")
async def delete_watchlist(
    watchlist_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> MessageResponse:
    """Delete a watchlist."""
    from app.models.watchlist import Watchlist  # type: ignore[import-untyped]

    result = await db.execute(
        select(Watchlist).where(
            Watchlist.id == watchlist_id,
            Watchlist.tenant_id == tenant_id,
        )
    )
    watchlist = result.scalar_one_or_none()
    if watchlist is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Watchlist not found")

    await db.delete(watchlist)
    await db.flush()

    return MessageResponse(message="Watchlist deleted successfully")
