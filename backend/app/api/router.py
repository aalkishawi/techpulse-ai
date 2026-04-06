"""Main API router — aggregates all sub-routers under /api/v1."""

from fastapi import APIRouter

from app.api.routes import (
    admin,
    alerts,
    analysis,
    auth,
    content,
    ingest,
    intelligence,
    process,
    research,
    settings,
    sources,
    video,
    watchlists,
)

api_router = APIRouter(prefix="/api/v1")

# Public / auth
api_router.include_router(auth.router)

# Core intelligence pipeline
api_router.include_router(ingest.router)
api_router.include_router(intelligence.router)
api_router.include_router(analysis.router)
api_router.include_router(process.router)

# Content & media
api_router.include_router(content.router)
api_router.include_router(video.router)

# Configuration
api_router.include_router(sources.router)
api_router.include_router(watchlists.router)

# Notifications
api_router.include_router(alerts.router)

# Autonomous research
api_router.include_router(research.router)

# Admin & settings
api_router.include_router(admin.router)
api_router.include_router(settings.router)
