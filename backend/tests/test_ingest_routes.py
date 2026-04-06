"""Tests for the ingestion API routes (/api/v1/ingest/*)."""
from __future__ import annotations

import io
import uuid
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from app.models.job import Job, JobStatus


# ---------- File upload ----------


@pytest.mark.asyncio
async def test_upload_file_queues_job(client: AsyncClient, auth_headers, test_tenant):
    """Uploading a supported file should return 202 and a queued job."""
    file_content = b"Sample PDF content"
    files = {"file": ("test.pdf", io.BytesIO(file_content), "application/pdf")}

    with patch("app.api.routes.ingest._enqueue_job", new_callable=AsyncMock):
        resp = await client.post(
            "/api/v1/ingest/upload",
            files=files,
            data={"output_types": "blog,linkedin", "tone": "professional_corporate"},
            headers=auth_headers,
        )

    assert resp.status_code == 202
    data = resp.json()
    assert "job_id" in data
    assert data["filename"] == "test.pdf"
    assert data["status"] == "queued"


@pytest.mark.asyncio
async def test_upload_unsupported_type_415(client: AsyncClient, auth_headers):
    """Uploading a file with an unsupported extension should return 415."""
    files = {"file": ("malware.exe", io.BytesIO(b"MZ"), "application/octet-stream")}

    resp = await client.post(
        "/api/v1/ingest/upload",
        files=files,
        headers=auth_headers,
    )
    assert resp.status_code == 415


# ---------- URL submission ----------


@pytest.mark.asyncio
async def test_submit_url_queues_job(client: AsyncClient, auth_headers, test_tenant):
    """Submitting a URL should return 202 and create a queued job."""
    with patch("app.api.routes.ingest._enqueue_job", new_callable=AsyncMock):
        resp = await client.post(
            "/api/v1/ingest/url",
            params={"url": "https://example.com/article"},
            headers=auth_headers,
        )

    assert resp.status_code == 202
    data = resp.json()
    assert "job_id" in data
    assert data["url"] == "https://example.com/article"
    assert data["status"] == "queued"


# ---------- Job listing ----------


@pytest.mark.asyncio
async def test_list_jobs_paginated(client: AsyncClient, auth_headers, make_job):
    """The jobs endpoint should return paginated results."""
    # Create a few jobs
    for _ in range(3):
        await make_job()

    resp = await client.get(
        "/api/v1/ingest/jobs",
        params={"page": 1, "page_size": 2},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 3
    assert len(data["items"]) == 2
    assert data["page"] == 1


# ---------- Job not found ----------


@pytest.mark.asyncio
async def test_get_job_not_found_404(client: AsyncClient, auth_headers):
    """Requesting a non-existent job should return 404."""
    fake_id = uuid.uuid4()
    resp = await client.get(
        f"/api/v1/ingest/jobs/{fake_id}",
        headers=auth_headers,
    )
    assert resp.status_code == 404
