"""Ingestion routes — file uploads, URL submissions, job tracking."""
from __future__ import annotations

import os
import tempfile
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id
from app.models.job import Job, JobStatus

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

ALLOWED_EXTENSIONS = {
    ".pdf", ".docx", ".doc", ".txt", ".md",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp",
    ".mp3", ".wav", ".m4a", ".ogg", ".flac",
    ".mp4", ".avi", ".mov", ".mkv", ".webm",
}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB


@router.post(
    "/upload",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Upload a file for ingestion",
)
async def upload_file(
    file: UploadFile = File(...),
    output_types: str = Form(""),
    tone: str = Form("professional_corporate"),
    brand_profile_id: str | None = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Accept a file upload, save to storage, and queue for processing."""
    filename = file.filename or "unnamed"
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {ext}",
        )

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File too large (100MB max)")

    # Save to local temp (production: upload to S3/MinIO via StorageService)
    upload_dir = os.path.join(tempfile.gettempdir(), "techpulse_uploads", str(tenant_id))
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{uuid.uuid4().hex}{ext}")
    with open(file_path, "wb") as f:
        f.write(contents)

    requested_outputs = [o.strip() for o in output_types.split(",") if o.strip()] if output_types else []

    job = Job(
        tenant_id=tenant_id,
        job_type="file_ingest",
        status=JobStatus.QUEUED,
        input_data={
            "file_path": file_path,
            "filename": filename,
            "file_size": len(contents),
            "content_type": file.content_type,
            "output_types": requested_outputs,
            "tone": tone,
            "brand_profile_id": brand_profile_id,
        },
        progress=0,
    )
    db.add(job)
    await db.flush()

    # Enqueue background processing via ARQ
    await _enqueue_job(str(job.id), str(tenant_id), file_path=file_path,
                       output_types=requested_outputs, tone=tone, brand_profile_id=brand_profile_id)

    return {
        "job_id": str(job.id),
        "filename": filename,
        "file_size": len(contents),
        "status": "queued",
        "output_types": requested_outputs,
    }


@router.post(
    "/url",
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit a URL for ingestion",
)
async def submit_url(
    url: str,
    output_types: list[str] | None = None,
    tone: str = "professional_corporate",
    brand_profile_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Submit a URL to be fetched, analyzed, and generate content."""
    job = Job(
        tenant_id=tenant_id,
        job_type="url_ingest",
        status=JobStatus.QUEUED,
        input_data={
            "url": url,
            "output_types": output_types or [],
            "tone": tone,
            "brand_profile_id": brand_profile_id,
        },
        progress=0,
    )
    db.add(job)
    await db.flush()

    await _enqueue_job(str(job.id), str(tenant_id), url=url,
                       output_types=output_types or [], tone=tone, brand_profile_id=brand_profile_id)

    return {"job_id": str(job.id), "url": url, "status": "queued", "output_types": output_types or []}


@router.get("/jobs", summary="List ingestion jobs")
async def list_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Return a paginated list of ingestion jobs."""
    base_q = select(Job).where(Job.tenant_id == tenant_id)
    total = (await db.execute(select(func.count()).select_from(base_q.subquery()))).scalar() or 0
    result = await db.execute(
        base_q.order_by(Job.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    return {
        "items": [_job_to_dict(j) for j in result.scalars().all()],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/jobs/{job_id}", summary="Get ingestion job details")
async def get_job(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
):
    """Return the current status of a single ingestion job."""
    result = await db.execute(select(Job).where(Job.id == job_id, Job.tenant_id == tenant_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return _job_to_dict(job)


def _job_to_dict(job: Job) -> dict:
    return {
        "id": str(job.id),
        "job_type": job.job_type,
        "status": job.status.value if hasattr(job.status, 'value') else job.status,
        "progress": job.progress,
        "input_data": job.input_data,
        "result_data": job.result_data,
        "error_message": job.error_message,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
    }


async def _enqueue_job(job_id: str, tenant_id: str, **kwargs):
    """Best-effort enqueue to ARQ. Silently fails if Redis unavailable."""
    try:
        from app.core.redis import get_redis_client
        redis = await get_redis_client()
        if redis:
            from arq import ArqRedis
            pool = redis.connection_pool
            arq = ArqRedis(pool)
            await arq.enqueue_job("process_ingestion", job_id=job_id, tenant_id=tenant_id, **kwargs)
    except Exception:
        pass
