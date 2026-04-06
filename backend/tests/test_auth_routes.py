"""Tests for authentication API routes (/api/v1/auth/*)."""
from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient

from tests.conftest import _make_access_token, _make_refresh_token


# ---------- Registration ----------


@pytest.mark.asyncio
async def test_register_new_user_creates_tenant(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={
        "email": "newuser@example.com",
        "password": "Str0ngP@ss1",
        "full_name": "New User",
        "tenant_name": "My Company",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_register_duplicate_email_409(client: AsyncClient, test_user):
    """Registering with an already-taken email should return 409."""
    resp = await client.post("/api/v1/auth/register", json={
        "email": "test@example.com",  # same as test_user
        "password": "AnotherP@ss1",
        "full_name": "Duplicate",
        "tenant_name": "Dup Org",
    })
    assert resp.status_code == 409


# ---------- Login ----------


@pytest.mark.asyncio
async def test_login_valid_credentials(client: AsyncClient, test_user):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "Str0ngP@ssw0rd",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_login_wrong_password_401(client: AsyncClient, test_user):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "WrongPassword1",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_email_401(client: AsyncClient):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "noone@example.com",
        "password": "Whatever123",
    })
    assert resp.status_code == 401


# ---------- Token refresh ----------


@pytest.mark.asyncio
async def test_refresh_token_valid(client: AsyncClient, test_user):
    refresh = _make_refresh_token(test_user.id)
    resp = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": refresh,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data


@pytest.mark.asyncio
async def test_refresh_token_invalid_401(client: AsyncClient):
    resp = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": "totally.invalid.token",
    })
    assert resp.status_code == 401


# ---------- /me ----------


@pytest.mark.asyncio
async def test_me_returns_current_user(client: AsyncClient, test_user, auth_headers):
    resp = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"


@pytest.mark.asyncio
async def test_me_no_token_401(client: AsyncClient):
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code in (401, 403)
