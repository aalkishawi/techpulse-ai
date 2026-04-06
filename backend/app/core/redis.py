"""Redis connection manager using redis.asyncio."""

from __future__ import annotations

from typing import AsyncGenerator

import redis.asyncio as aioredis
from redis.asyncio import Redis

from app.core.config import get_settings

_pool: aioredis.ConnectionPool | None = None


def _get_pool() -> aioredis.ConnectionPool:
    global _pool  # noqa: PLW0603
    if _pool is None:
        settings = get_settings()
        _pool = aioredis.ConnectionPool.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            max_connections=20,
        )
    return _pool


def get_redis_client() -> Redis:
    """Return an async Redis client backed by a shared connection pool."""
    return aioredis.Redis(connection_pool=_get_pool())


async def get_redis() -> AsyncGenerator[Redis, None]:
    """FastAPI dependency that yields an async Redis client."""
    client = get_redis_client()
    try:
        yield client
    finally:
        await client.aclose()


async def close_redis() -> None:
    """Shut down the connection pool (call during app shutdown)."""
    global _pool  # noqa: PLW0603
    if _pool is not None:
        await _pool.disconnect()
        _pool = None


async def ping_redis() -> bool:
    """Health-check helper — returns True if Redis responds to PING."""
    client = get_redis_client()
    try:
        return await client.ping()
    except Exception:
        return False
    finally:
        await client.aclose()
