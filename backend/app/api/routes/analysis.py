"""Analysis routes — view and trigger analyses for intelligence items."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.schemas.analysis import AnalysisListResponse, AnalysisResponse

router = APIRouter(prefix="/intelligence", tags=["Analysis"])


@router.get(
    "/{item_id}/analyses",
    response_model=AnalysisListResponse,
    summary="List analyses for an intelligence item",
)
async def list_analyses(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> AnalysisListResponse:
    """Return all analysis records attached to the given intelligence item."""
    from app.models.intelligence_item import IntelligenceItem  # type: ignore[import-untyped]
    from app.models.analysis import Analysis  # type: ignore[import-untyped]

    # Verify item belongs to tenant
    item_result = await db.execute(
        select(IntelligenceItem).where(
            IntelligenceItem.id == item_id,
            IntelligenceItem.tenant_id == tenant_id,
        )
    )
    if item_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intelligence item not found",
        )

    result = await db.execute(
        select(Analysis)
        .where(Analysis.intelligence_item_id == item_id)
        .order_by(Analysis.created_at.desc())
    )
    analyses = result.scalars().all()

    return AnalysisListResponse(
        items=[AnalysisResponse.model_validate(a) for a in analyses],
        total=len(analyses),
    )


@router.post(
    "/{item_id}/analyze",
    response_model=AnalysisResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger re-analysis of an intelligence item",
)
async def trigger_analysis(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> AnalysisResponse:
    """Queue a new LLM analysis for the specified intelligence item.

    The analysis runs asynchronously; the returned object will have
    a 'pending' status that can be polled via the list endpoint.
    """
    from app.models.intelligence_item import IntelligenceItem  # type: ignore[import-untyped]
    from app.models.analysis import Analysis  # type: ignore[import-untyped]

    item_result = await db.execute(
        select(IntelligenceItem).where(
            IntelligenceItem.id == item_id,
            IntelligenceItem.tenant_id == tenant_id,
        )
    )
    item = item_result.scalar_one_or_none()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intelligence item not found",
        )

    # Create a placeholder analysis record
    analysis = Analysis(
        intelligence_item_id=item_id,
        analysis_type="comprehensive",
        content="",  # Will be populated by the worker
        model_used="pending",
        confidence_score=None,
    )
    db.add(analysis)
    await db.flush()

    # TODO: Enqueue the actual LLM analysis job
    # await enqueue_analysis_job(analysis.id, item_id)

    return AnalysisResponse.model_validate(analysis)
