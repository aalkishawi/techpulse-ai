"""FastAPI application entry point — lifespan, CORS, middleware, routers."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from app.core.config import get_settings
from app.core.database import engine, init_db_extensions
from app.core.middleware import register_middleware
from app.core.redis import close_redis, ping_redis

logger = structlog.get_logger(__name__)

# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup / shutdown lifecycle hook."""
    settings = get_settings()
    await logger.ainfo("starting", app=settings.APP_NAME, env=settings.ENVIRONMENT.value)

    # Ensure pgvector and uuid-ossp extensions exist
    await init_db_extensions()

    # Verify Redis is reachable
    if await ping_redis():
        await logger.ainfo("redis_connected")
    else:
        await logger.awarning("redis_unavailable — background jobs will not run")

    yield

    # Shutdown
    await close_redis()
    await engine.dispose()
    await logger.ainfo("shutdown_complete")


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )

    # --- CORS ---
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Custom middleware ---
    register_middleware(app)

    # --- Routers ---
    _include_routers(app)

    # --- Health check ---
    @app.get("/health", tags=["system"], status_code=status.HTTP_200_OK)
    async def health_check() -> dict[str, str]:
        return {"status": "healthy", "app": settings.APP_NAME}

    return app


def _include_routers(app: FastAPI) -> None:
    """Import and mount API routers."""
    from app.api.router import api_router
    from app.api.routes.websocket import router as ws_router
    app.include_router(api_router)
    app.include_router(ws_router)


# Module-level app instance for uvicorn: `uvicorn app.main:app`
app = create_app()
