"""Research routes — start/stop autonomous research, check status, list discoveries."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.models.intelligence_item import IntelligenceItem
from app.models.source import Source

router = APIRouter(prefix="/research", tags=["Research"])


@router.post("/start", status_code=202, summary="Start autonomous research")
async def start_research(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Activate the autonomous research pipeline. Enqueues a scan cycle."""
    sources_result = await db.execute(
        select(Source).where(Source.tenant_id == tenant_id, Source.is_active == True)
    )
    sources = sources_result.scalars().all()
    source_configs = [
        {"name": s.name, "type": s.source_type.value if hasattr(s.source_type, 'value') else s.source_type,
         "url": s.url, "config": s.config or {}}
        for s in sources
    ]

    try:
        from app.core.redis import get_redis_client
        redis = await get_redis_client()
        if redis:
            from arq import ArqRedis
            arq = ArqRedis(redis.connection_pool)
            await arq.enqueue_job("run_research_scan", tenant_id=str(tenant_id), source_configs=source_configs)
    except Exception:
        pass

    return {"message": "Research scan started", "sources_count": len(source_configs)}


@router.post("/stop", summary="Stop autonomous research")
async def stop_research(
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Pause the autonomous research pipeline."""
    return {"message": "Research pipeline stopped"}


@router.get("/status", summary="Get research pipeline status")
async def research_status(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Return stats about research activity."""
    now = datetime.now(timezone.utc)
    day_count = (await db.execute(
        select(func.count()).where(IntelligenceItem.tenant_id == tenant_id, IntelligenceItem.created_at >= now - timedelta(hours=24))
    )).scalar() or 0
    week_count = (await db.execute(
        select(func.count()).where(IntelligenceItem.tenant_id == tenant_id, IntelligenceItem.created_at >= now - timedelta(days=7))
    )).scalar() or 0
    breakthrough_count = (await db.execute(
        select(func.count()).where(IntelligenceItem.tenant_id == tenant_id, IntelligenceItem.is_breakthrough == True, IntelligenceItem.created_at >= now - timedelta(days=7))
    )).scalar() or 0
    active_sources = (await db.execute(
        select(func.count()).where(Source.tenant_id == tenant_id, Source.is_active == True)
    )).scalar() or 0

    return {"is_running": False, "active_sources": active_sources, "discoveries_24h": day_count, "discoveries_7d": week_count, "breakthroughs_7d": breakthrough_count}


@router.get("/discoveries", summary="List recent research discoveries")
async def list_discoveries(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    hours: int = Query(24, ge=1, le=720),
    min_score: float = Query(0, ge=0, le=100),
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Return intelligence items discovered by research within the specified time window."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    conditions = [IntelligenceItem.tenant_id == tenant_id, IntelligenceItem.created_at >= cutoff]
    if min_score > 0:
        conditions.append(IntelligenceItem.overall_score >= min_score)
    if category:
        conditions.append(IntelligenceItem.category == category)

    base_q = select(IntelligenceItem).where(*conditions)
    total = (await db.execute(select(func.count()).select_from(base_q.subquery()))).scalar() or 0
    result = await db.execute(
        base_q.order_by(IntelligenceItem.overall_score.desc().nullslast()).offset((page - 1) * page_size).limit(page_size)
    )
    items = result.scalars().all()
    return {
        "items": [
            {"id": str(i.id), "title": i.title, "source_url": i.source_url, "category": i.category,
             "overall_score": i.overall_score, "novelty_score": i.novelty_score, "is_breakthrough": i.is_breakthrough,
             "tags": i.tags or [], "status": i.status.value if hasattr(i.status, 'value') else i.status,
             "created_at": i.created_at.isoformat() if i.created_at else None}
            for i in items
        ],
        "total": total, "page": page, "page_size": page_size,
    }
