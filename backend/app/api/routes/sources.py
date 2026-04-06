"""Source CRUD routes — manage intelligence data sources."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.schemas.common import MessageResponse
from app.schemas.source import (
    SourceCreate,
    SourceListResponse,
    SourceResponse,
    SourceUpdate,
)

router = APIRouter(prefix="/sources", tags=["Sources"])


@router.get("", response_model=SourceListResponse, summary="List sources")
async def list_sources(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    source_type: str | None = None,
    is_active: bool | None = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> SourceListResponse:
    """Return a paginated list of configured data sources."""
    from app.models.source import Source  # type: ignore[import-untyped]

    conditions = [Source.tenant_id == tenant_id]
    if source_type:
        conditions.append(Source.source_type == source_type)
    if is_active is not None:
        conditions.append(Source.is_active == is_active)

    base_q = select(Source).where(and_(*conditions))

    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    result = await db.execute(
        base_q.order_by(Source.created_at.desc()).offset(offset).limit(page_size)
    )
    items = result.scalars().all()

    return SourceListResponse(
        items=[SourceResponse.model_validate(s) for s in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.post(
    "",
    response_model=SourceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new source",
)
async def create_source(
    body: SourceCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> SourceResponse:
    """Register a new data source for the current tenant."""
    from app.models.source import Source  # type: ignore[import-untyped]

    source = Source(
        tenant_id=tenant_id,
        name=body.name,
        source_type=body.source_type,
        url=str(body.url),
        schedule_cron=body.schedule_cron,
        config=body.config,
        is_active=body.is_active,
    )
    db.add(source)
    await db.flush()

    return SourceResponse.model_validate(source)


@router.put("/{source_id}", response_model=SourceResponse, summary="Update a source")
async def update_source(
    source_id: uuid.UUID,
    body: SourceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> SourceResponse:
    """Update an existing data source."""
    from app.models.source import Source  # type: ignore[import-untyped]

    result = await db.execute(
        select(Source).where(Source.id == source_id, Source.tenant_id == tenant_id)
    )
    source = result.scalar_one_or_none()
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "url" and value is not None:
            value = str(value)
        setattr(source, field, value)

    await db.flush()
    return SourceResponse.model_validate(source)


@router.delete("/{source_id}", response_model=MessageResponse, summary="Delete a source")
async def delete_source(
    source_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> MessageResponse:
    """Deactivate a source (soft delete)."""
    from app.models.source import Source  # type: ignore[import-untyped]

    result = await db.execute(
        select(Source).where(Source.id == source_id, Source.tenant_id == tenant_id)
    )
    source = result.scalar_one_or_none()
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    source.is_active = False
    await db.flush()

    return MessageResponse(message="Source deactivated successfully")
