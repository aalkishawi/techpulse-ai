"""Video-package routes — view, render, check status."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.schemas.video import VideoPackageResponse, VideoRenderRequest

router = APIRouter(prefix="/video", tags=["Video"])


@router.get(
    "/{content_id}",
    response_model=VideoPackageResponse,
    summary="Get video package for content",
)
async def get_video_package(
    content_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> VideoPackageResponse:
    """Return the video package associated with a content output."""
    from app.models.video_package import VideoPackage  # type: ignore[import-untyped]

    result = await db.execute(
        select(VideoPackage).where(
            VideoPackage.content_id == content_id,
            VideoPackage.tenant_id == tenant_id,
        )
    )
    video = result.scalar_one_or_none()
    if video is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video package not found",
        )

    return VideoPackageResponse.model_validate(video)


@router.post(
    "/{content_id}/render",
    response_model=VideoPackageResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Start video render",
)
async def render_video(
    content_id: uuid.UUID,
    body: VideoRenderRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> VideoPackageResponse:
    """Queue a video render job for the given content output.

    Returns immediately with a 'pending' status. Poll the status
    endpoint to track render progress.
    """
    from app.models.video_package import VideoPackage  # type: ignore[import-untyped]
    from app.models.content_output import ContentOutput  # type: ignore[import-untyped]

    # Verify content exists and belongs to tenant
    content_result = await db.execute(
        select(ContentOutput).where(
            ContentOutput.id == content_id,
            ContentOutput.tenant_id == tenant_id,
        )
    )
    if content_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Content output not found",
        )

    # Check for existing render
    existing = await db.execute(
        select(VideoPackage).where(
            VideoPackage.content_id == content_id,
            VideoPackage.status.in_(["pending", "rendering"]),
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A render is already in progress for this content",
        )

    video = VideoPackage(
        content_id=content_id,
        tenant_id=tenant_id,
        status="pending",
        resolution=body.resolution,
        format=body.format,
    )
    db.add(video)
    await db.flush()

    # TODO: Enqueue video render job
    # await enqueue_video_render(video.id, content_id, body)

    return VideoPackageResponse.model_validate(video)


@router.get(
    "/{content_id}/status",
    response_model=VideoPackageResponse,
    summary="Check video render status",
)
async def video_status(
    content_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> VideoPackageResponse:
    """Return the latest render status for the given content output."""
    from app.models.video_package import VideoPackage  # type: ignore[import-untyped]

    result = await db.execute(
        select(VideoPackage)
        .where(
            VideoPackage.content_id == content_id,
            VideoPackage.tenant_id == tenant_id,
        )
        .order_by(VideoPackage.created_at.desc())
    )
    video = result.scalars().first()
    if video is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No video package found for this content",
        )

    return VideoPackageResponse.model_validate(video)
