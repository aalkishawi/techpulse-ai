"""Content-generation routes — generate, list, edit, publish, delete."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.schemas.common import MessageResponse
from app.schemas.content import (
    ContentGenerateRequest,
    ContentListResponse,
    ContentOutputResponse,
    ContentOutputUpdate,
)

router = APIRouter(prefix="/content", tags=["Content"])


@router.post(
    "/generate",
    response_model=list[ContentOutputResponse],
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate content from an intelligence item",
)
async def generate_content(
    body: ContentGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> list[ContentOutputResponse]:
    """Kick off content generation for the requested output types.

    Each output type creates a separate ContentOutput record. Generation
    runs asynchronously; records are returned immediately with status 'draft'.
    """
    from app.models.intelligence_item import IntelligenceItem  # type: ignore[import-untyped]
    from app.models.content_output import ContentOutput  # type: ignore[import-untyped]

    # Verify item belongs to tenant
    item_result = await db.execute(
        select(IntelligenceItem).where(
            IntelligenceItem.id == body.item_id,
            IntelligenceItem.tenant_id == tenant_id,
        )
    )
    item = item_result.scalar_one_or_none()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intelligence item not found",
        )

    outputs: list[ContentOutput] = []
    for output_type in body.output_types:
        content_output = ContentOutput(
            tenant_id=tenant_id,
            intelligence_item_id=body.item_id,
            output_type=output_type.value,
            title="",  # Populated by generation worker
            body="",
            tone=body.tone.value,
            status="draft",
            brand_profile_id=body.brand_profile_id,
            created_by=current_user.id,
        )
        db.add(content_output)
        outputs.append(content_output)

    await db.flush()

    # Enqueue content generation via ARQ
    try:
        from app.core.redis import get_redis_client
        redis = await get_redis_client()
        if redis:
            from arq import ArqRedis
            arq = ArqRedis(redis.connection_pool)
            for output in outputs:
                await arq.enqueue_job(
                    "process_ingestion",
                    job_id=str(output.id),
                    tenant_id=str(tenant_id),
                    output_types=[o.value for o in body.output_types],
                    tone=body.tone.value if hasattr(body.tone, 'value') else body.tone,
                    brand_profile_id=str(body.brand_profile_id) if body.brand_profile_id else None,
                )
    except Exception:
        pass  # Queue unavailable

    return [ContentOutputResponse.model_validate(o) for o in outputs]


@router.get("", response_model=ContentListResponse, summary="List content outputs")
async def list_content(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    output_type: str | None = None,
    status_filter: str | None = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> ContentListResponse:
    """Return a paginated list of generated content for the current tenant."""
    from app.models.content_output import ContentOutput  # type: ignore[import-untyped]

    conditions = [ContentOutput.tenant_id == tenant_id]
    if output_type:
        conditions.append(ContentOutput.output_type == output_type)
    if status_filter:
        conditions.append(ContentOutput.status == status_filter)

    from sqlalchemy import and_

    base_q = select(ContentOutput).where(and_(*conditions))

    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    result = await db.execute(
        base_q.order_by(ContentOutput.created_at.desc()).offset(offset).limit(page_size)
    )
    items = result.scalars().all()

    return ContentListResponse(
        items=[ContentOutputResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/{content_id}", response_model=ContentOutputResponse, summary="Get content output")
async def get_content(
    content_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> ContentOutputResponse:
    """Return a single content output by ID."""
    from app.models.content_output import ContentOutput  # type: ignore[import-untyped]

    result = await db.execute(
        select(ContentOutput).where(
            ContentOutput.id == content_id,
            ContentOutput.tenant_id == tenant_id,
        )
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")

    return ContentOutputResponse.model_validate(item)


@router.put("/{content_id}", response_model=ContentOutputResponse, summary="Update content output")
async def update_content(
    content_id: uuid.UUID,
    body: ContentOutputUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> ContentOutputResponse:
    """Edit a content output (title, body, tone, status)."""
    from app.models.content_output import ContentOutput  # type: ignore[import-untyped]

    result = await db.execute(
        select(ContentOutput).where(
            ContentOutput.id == content_id,
            ContentOutput.tenant_id == tenant_id,
        )
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(value, "value"):
            value = value.value
        setattr(item, field, value)

    await db.flush()
    return ContentOutputResponse.model_validate(item)


@router.post(
    "/{content_id}/publish",
    response_model=ContentOutputResponse,
    summary="Publish content",
)
async def publish_content(
    content_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> ContentOutputResponse:
    """Mark content as published and trigger distribution.

    Sets status to 'published' and records the publish timestamp.
    """
    from app.models.content_output import ContentOutput  # type: ignore[import-untyped]
    from datetime import datetime, timezone

    result = await db.execute(
        select(ContentOutput).where(
            ContentOutput.id == content_id,
            ContentOutput.tenant_id == tenant_id,
        )
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")

    if item.status == "published":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Content is already published",
        )

    item.status = "published"
    item.published_at = datetime.now(timezone.utc)
    await db.flush()

    # Trigger distribution via publishing service
    try:
        from app.services.publishing.publisher import PublishingService, PublishChannel
        publisher = PublishingService()
        await publisher.publish(PublishChannel.DOWNLOAD, item.title, item.body or item.content or "")
    except Exception:
        pass  # Publishing failure is non-fatal

    return ContentOutputResponse.model_validate(item)


@router.delete("/{content_id}", response_model=MessageResponse, summary="Delete content output")
async def delete_content(
    content_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> MessageResponse:
    """Delete a content output."""
    from app.models.content_output import ContentOutput  # type: ignore[import-untyped]

    result = await db.execute(
        select(ContentOutput).where(
            ContentOutput.id == content_id,
            ContentOutput.tenant_id == tenant_id,
        )
    )
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")

    await db.delete(item)
    await db.flush()

    return MessageResponse(message="Content deleted successfully")
