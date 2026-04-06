"""Intelligence-item routes — listing, detail, deletion."""

from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.schemas.common import MessageResponse
from app.schemas.intelligence import (
    IntelligenceCategory,
    IntelligenceFilterParams,
    IntelligenceItemResponse,
    IntelligenceListResponse,
    IntelligenceStatus,
)

router = APIRouter(prefix="/intelligence", tags=["Intelligence"])


@router.get("", response_model=IntelligenceListResponse, summary="List intelligence items")
async def list_intelligence(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    min_score: float | None = Query(None, ge=0, le=100),
    max_score: float | None = Query(None, ge=0, le=100),
    category: IntelligenceCategory | None = None,
    status_filter: IntelligenceStatus | None = Query(None, alias="status"),
    source_id: uuid.UUID | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    search: str | None = Query(None, max_length=255),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> IntelligenceListResponse:
    """Return a filtered, sorted, paginated list of intelligence items."""
    from app.models.intelligence_item import IntelligenceItem  # type: ignore[import-untyped]

    conditions = [IntelligenceItem.tenant_id == tenant_id]

    if min_score is not None:
        conditions.append(IntelligenceItem.overall_score >= min_score)
    if max_score is not None:
        conditions.append(IntelligenceItem.overall_score <= max_score)
    if category is not None:
        conditions.append(IntelligenceItem.category == category.value)
    if status_filter is not None:
        conditions.append(IntelligenceItem.status == status_filter.value)
    if source_id is not None:
        conditions.append(IntelligenceItem.source_id == source_id)
    if date_from:
        conditions.append(IntelligenceItem.created_at >= datetime.fromisoformat(date_from))
    if date_to:
        conditions.append(IntelligenceItem.created_at <= datetime.fromisoformat(date_to))
    if search:
        conditions.append(IntelligenceItem.title.ilike(f"%{search}%"))

    base_q = select(IntelligenceItem).where(and_(*conditions))

    # Count
    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar() or 0

    # Sort
    sort_col = getattr(IntelligenceItem, sort_by, IntelligenceItem.created_at)
    order = sort_col.desc() if sort_order == "desc" else sort_col.asc()

    offset = (page - 1) * page_size
    result = await db.execute(base_q.order_by(order).offset(offset).limit(page_size))
    items = result.scalars().all()

    return IntelligenceListResponse(
        items=[IntelligenceItemResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/{item_id}", response_model=IntelligenceItemResponse, summary="Get intelligence item")
async def get_intelligence_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> IntelligenceItemResponse:
    """Return the full details of a single intelligence item."""
    from app.models.intelligence_item import IntelligenceItem  # type: ignore[import-untyped]

    result = await db.execute(
        select(IntelligenceItem).where(
            IntelligenceItem.id == item_id,
            IntelligenceItem.tenant_id == tenant_id,
        )
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Intelligence item not found")

    return IntelligenceItemResponse.model_validate(item)


@router.delete(
    "/{item_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete an intelligence item",
)
async def delete_intelligence_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> MessageResponse:
    """Soft-delete an intelligence item by setting status to 'archived'."""
    from app.models.intelligence_item import IntelligenceItem  # type: ignore[import-untyped]

    result = await db.execute(
        select(IntelligenceItem).where(
            IntelligenceItem.id == item_id,
            IntelligenceItem.tenant_id == tenant_id,
        )
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Intelligence item not found")

    item.status = "archived"
    await db.flush()

    return MessageResponse(message="Intelligence item archived successfully")
