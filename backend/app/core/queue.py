"""ARQ job queue setup with worker settings."""

from __future__ import annotations

from typing import Any

import redis.asyncio as aioredis
from arq import create_pool
from arq.connections import ArqRedis, RedisSettings

from app.core.config import get_settings


def get_redis_settings() -> RedisSettings:
    """Parse REDIS_URL into ARQ RedisSettings."""
    settings = get_settings()
    url = settings.REDIS_URL  # e.g. redis://localhost:6379/0

    # Parse the URL components
    from urllib.parse import urlparse

    parsed = urlparse(url)
    return RedisSettings(
        host=parsed.hostname or "localhost",
        port=parsed.port or 6379,
        database=int(parsed.path.lstrip("/") or 0),
        password=parsed.password,
    )


async def get_arq_pool() -> ArqRedis:
    """Create and return an ARQ Redis connection pool."""
    return await create_pool(get_redis_settings())


async def enqueue_job(
    function_name: str,
    *args: Any,
    _queue_name: str | None = None,
    _defer_by: float | None = None,
    **kwargs: Any,
) -> Any:
    """Convenience helper to enqueue an ARQ job from application code."""
    pool = await get_arq_pool()
    try:
        job = await pool.enqueue_job(
            function_name,
            *args,
            _queue_name=_queue_name,
            _defer_by=_defer_by,
            **kwargs,
        )
        return job
    finally:
        await pool.aclose()


# ---------------------------------------------------------------------------
# Sample task stubs — replace with real implementations in app/tasks/
# ---------------------------------------------------------------------------


async def process_intelligence_report(ctx: dict[str, Any], report_id: str) -> dict[str, Any]:
    """Placeholder task: process a technology intelligence report."""
    # Real implementation will call LLM pipeline, store results, etc.
    return {"status": "completed", "report_id": report_id}


async def generate_embeddings(ctx: dict[str, Any], document_id: str) -> dict[str, Any]:
    """Placeholder task: generate vector embeddings for a document."""
    return {"status": "completed", "document_id": document_id}


async def send_notification_email(
    ctx: dict[str, Any], recipient: str, subject: str, body: str
) -> dict[str, Any]:
    """Placeholder task: send an email notification."""
    return {"status": "sent", "recipient": recipient}


# ---------------------------------------------------------------------------
# ARQ WorkerSettings — discovered by `arq app.core.queue.WorkerSettings`
# ---------------------------------------------------------------------------


class WorkerSettings:
    """ARQ worker configuration.

    Start the worker with:
        arq app.core.queue.WorkerSettings
    """

    functions = [
        process_intelligence_report,
        generate_embeddings,
        send_notification_email,
    ]

    redis_settings = get_redis_settings()

    max_jobs = get_settings().ARQ_MAX_JOBS
    job_timeout = get_settings().ARQ_JOB_TIMEOUT

    # Retry failed jobs up to 3 times with exponential backoff
    max_tries = 3

    # Health-check interval (seconds)
    health_check_interval = 30

    async def on_startup(self, ctx: dict[str, Any]) -> None:
        """Called when the worker starts — initialise shared resources."""
        from app.core.database import engine

        ctx["db_engine"] = engine

    async def on_shutdown(self, ctx: dict[str, Any]) -> None:
        """Called when the worker shuts down — clean up."""
        db_engine = ctx.get("db_engine")
        if db_engine:
            await db_engine.dispose()
