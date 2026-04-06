"""Alert / notification routes — list, mark read, unread count."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.schemas.alert import (
    AlertListResponse,
    AlertMarkReadRequest,
    AlertResponse,
)
from app.schemas.common import MessageResponse

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=AlertListResponse, summary="List alerts")
async def list_alerts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_read: bool | None = None,
    severity: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> AlertListResponse:
    """Return a paginated list of alerts for the current tenant/user."""
    from app.models.alert import Alert  # type: ignore[import-untyped]

    conditions = [Alert.tenant_id == tenant_id]
    # Show alerts targeted at this user or tenant-wide (user_id IS NULL)
    conditions.append(
        (Alert.user_id == current_user.id) | (Alert.user_id.is_(None))
    )
    if is_read is not None:
        conditions.append(Alert.is_read == is_read)
    if severity:
        conditions.append(Alert.severity == severity)

    base_q = select(Alert).where(and_(*conditions))

    total_result = await db.execute(select(func.count()).select_from(base_q.subquery()))
    total = total_result.scalar() or 0

    # Unread count (always computed)
    unread_q = select(func.count()).select_from(
        select(Alert)
        .where(
            Alert.tenant_id == tenant_id,
            (Alert.user_id == current_user.id) | (Alert.user_id.is_(None)),
            Alert.is_read == False,  # noqa: E712
        )
        .subquery()
    )
    unread_result = await db.execute(unread_q)
    unread_count = unread_result.scalar() or 0

    offset = (page - 1) * page_size
    result = await db.execute(
        base_q.order_by(Alert.created_at.desc()).offset(offset).limit(page_size)
    )
    items = result.scalars().all()

    return AlertListResponse(
        items=[AlertResponse.model_validate(a) for a in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
        unread_count=unread_count,
    )


@router.post("/mark-read", response_model=MessageResponse, summary="Mark alerts as read")
async def mark_read(
    body: AlertMarkReadRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> MessageResponse:
    """Mark one or more alerts as read."""
    from app.models.alert import Alert  # type: ignore[import-untyped]

    await db.execute(
        update(Alert)
        .where(
            Alert.id.in_(body.alert_ids),
            Alert.tenant_id == tenant_id,
        )
        .values(is_read=True)
    )
    await db.flush()

    return MessageResponse(message=f"{len(body.alert_ids)} alert(s) marked as read")


@router.get("/unread-count", summary="Get unread alert count")
async def unread_count(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> dict:
    """Return the number of unread alerts for the current user."""
    from app.models.alert import Alert  # type: ignore[import-untyped]

    result = await db.execute(
        select(func.count()).select_from(
            select(Alert)
            .where(
                Alert.tenant_id == tenant_id,
                (Alert.user_id == current_user.id) | (Alert.user_id.is_(None)),
                Alert.is_read == False,  # noqa: E712
            )
            .subquery()
        )
    )
    count = result.scalar() or 0

    return {"unread_count": count}
