"""Tests for app.core.security — password hashing, JWT creation & decoding."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from jose import jwt

from app.core.security import (
    Role,
    TokenType,
    create_token,
    create_token_pair,
    decode_token,
    hash_password,
    verify_password,
)

# Reuse the test settings wired up by conftest
from tests.conftest import _TEST_ALGORITHM, _TEST_SECRET


# ---------- password hashing ----------


@pytest.mark.asyncio
async def test_hash_password_returns_different_from_plain():
    plain = "SuperSecret123!"
    hashed = hash_password(plain)
    assert hashed != plain
    assert hashed.startswith("$2b$")  # bcrypt prefix


@pytest.mark.asyncio
async def test_verify_password_correct():
    plain = "SuperSecret123!"
    hashed = hash_password(plain)
    assert verify_password(plain, hashed) is True


@pytest.mark.asyncio
async def test_verify_password_wrong():
    hashed = hash_password("correct-password")
    assert verify_password("wrong-password", hashed) is False


# ---------- JWT creation ----------


@pytest.mark.asyncio
async def test_create_access_token_contains_sub():
    user_id = uuid.uuid4()
    tenant_id = uuid.uuid4()
    token = create_token(user_id, tenant_id, Role.EDITOR, TokenType.ACCESS)

    payload = jwt.decode(token, _TEST_SECRET, algorithms=[_TEST_ALGORITHM])
    assert payload["sub"] == str(user_id)
    assert payload["tenant_id"] == str(tenant_id)
    assert payload["role"] == "editor"
    assert payload["type"] == "access"


@pytest.mark.asyncio
async def test_create_access_token_expires():
    user_id = uuid.uuid4()
    tenant_id = uuid.uuid4()
    token = create_token(user_id, tenant_id, Role.VIEWER, TokenType.ACCESS)

    payload = jwt.decode(token, _TEST_SECRET, algorithms=[_TEST_ALGORITHM])
    exp = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    now = datetime.now(timezone.utc)

    # Token should expire ~30 minutes from now (the test default)
    assert exp > now
    assert exp < now + timedelta(minutes=35)


# ---------- JWT decoding ----------


@pytest.mark.asyncio
async def test_decode_valid_token():
    user_id = uuid.uuid4()
    tenant_id = uuid.uuid4()
    token = create_token(user_id, tenant_id, Role.ADMIN, TokenType.ACCESS)

    payload = decode_token(token)
    assert payload.sub == str(user_id)
    assert payload.type == "access"
    assert payload.role == "admin"


@pytest.mark.asyncio
async def test_decode_expired_token_raises():
    """An expired JWT should cause decode_token to raise HTTP 401."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(uuid.uuid4()),
        "tenant_id": str(uuid.uuid4()),
        "role": "viewer",
        "type": "access",
        "exp": now - timedelta(hours=1),
        "iat": now - timedelta(hours=2),
        "jti": str(uuid.uuid4()),
    }
    token = jwt.encode(payload, _TEST_SECRET, algorithm=_TEST_ALGORITHM)

    with pytest.raises(HTTPException) as exc_info:
        decode_token(token)
    assert exc_info.value.status_code == 401
