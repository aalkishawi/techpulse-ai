"""Tests for the content API routes (/api/v1/content/*)."""
from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from app.models.content_output import ContentOutput, OutputStatus
from app.models.intelligence_item import IntelligenceItem


# ---------- List content ----------


@pytest.mark.asyncio
async def test_list_content_empty(client: AsyncClient, auth_headers):
    """Listing content when none exists should return an empty page."""
    resp = await client.get("/api/v1/content", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 0
    assert data["items"] == []


# ---------- Generate content ----------


@pytest.mark.asyncio
async def test_generate_content_creates_records(
    client: AsyncClient, auth_headers, make_intelligence_item, db_session
):
    """Generating content should create ContentOutput records and return 202."""
    item = await make_intelligence_item()

    with patch("app.api.routes.content.get_redis_client", new_callable=AsyncMock, side_effect=Exception("no redis")):
        resp = await client.post(
            "/api/v1/content/generate",
            json={
                "item_id": str(item.id),
                "output_types": ["blog_post", "linkedin_post"],
                "tone": "professional",
            },
            headers=auth_headers,
        )

    assert resp.status_code == 202
    data = resp.json()
    assert len(data) == 2


# ---------- Get content by ID ----------


@pytest.mark.asyncio
async def test_get_content_by_id(
    client: AsyncClient, auth_headers, make_intelligence_item, make_content_output
):
    item = await make_intelligence_item()
    output = await make_content_output(item_id=item.id)

    resp = await client.get(
        f"/api/v1/content/{output.id}",
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == str(output.id)


# ---------- Update content ----------


@pytest.mark.asyncio
async def test_update_content(
    client: AsyncClient, auth_headers, make_intelligence_item, make_content_output
):
    item = await make_intelligence_item()
    output = await make_content_output(item_id=item.id)

    resp = await client.put(
        f"/api/v1/content/{output.id}",
        json={"title": "Updated Title"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Updated Title"


# ---------- Publish content ----------


@pytest.mark.asyncio
async def test_publish_content_sets_status(
    client: AsyncClient, auth_headers, make_intelligence_item, make_content_output
):
    item = await make_intelligence_item()
    output = await make_content_output(item_id=item.id, status=OutputStatus.DRAFT)

    with patch("app.api.routes.content.PublishingService", side_effect=ImportError):
        resp = await client.post(
            f"/api/v1/content/{output.id}/publish",
            headers=auth_headers,
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "published"
    assert data["published_at"] is not None


# ---------- Delete content ----------


@pytest.mark.asyncio
async def test_delete_content(
    client: AsyncClient, auth_headers, make_intelligence_item, make_content_output
):
    item = await make_intelligence_item()
    output = await make_content_output(item_id=item.id)

    resp = await client.delete(
        f"/api/v1/content/{output.id}",
        headers=auth_headers,
    )
    assert resp.status_code == 200

    # Verify it's gone
    resp2 = await client.get(
        f"/api/v1/content/{output.id}",
        headers=auth_headers,
    )
    assert resp2.status_code == 404
