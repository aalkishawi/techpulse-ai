"""
Shared test fixtures for the TechPulse AI backend test suite.

Uses SQLite async for speed (no PostgreSQL dependency in unit tests).
Provides database sessions, HTTP test client, auth helpers, and
factory fixtures for common model instances.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from jose import jwt
from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

# ---------------------------------------------------------------------------
# Patch settings BEFORE any app code is imported so every module sees the
# test configuration (SQLite URL, deterministic secret, etc.).
# ---------------------------------------------------------------------------

_TEST_SECRET = "test-secret-key-for-unit-tests"
_TEST_ALGORITHM = "HS256"

import app.core.config as _config_mod  # noqa: E402

_original_get_settings = _config_mod.get_settings


def _test_settings():
    """Return a Settings instance tweaked for tests."""
    settings = _config_mod.Settings(
        DATABASE_URL="sqlite+aiosqlite:///",
        SECRET_KEY=_TEST_SECRET,
        JWT_ALGORITHM=_TEST_ALGORITHM,
        JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30,
        JWT_REFRESH_TOKEN_EXPIRE_DAYS=7,
        REDIS_URL="redis://localhost:6379/15",
        ANTHROPIC_API_KEY="test-anthropic-key",
        OPENAI_API_KEY="test-openai-key",
    )
    return settings


# Monkey-patch so every call to get_settings() returns the test version.
_config_mod.get_settings = _test_settings  # type: ignore[assignment]

# Now safe to import application code.
from app.models.base import Base  # noqa: E402
from app.models.tenant import Tenant  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.models.intelligence_item import IntelligenceItem, IntelligenceStatus  # noqa: E402
from app.models.content_output import ContentOutput, OutputStatus  # noqa: E402
from app.models.job import Job, JobStatus  # noqa: E402

# ---------------------------------------------------------------------------
# Database engine & session (in-memory SQLite)
# ---------------------------------------------------------------------------

# We build a dedicated test engine instead of reusing the production one.
_test_engine = create_async_engine(
    "sqlite+aiosqlite:///",
    echo=False,
    connect_args={"check_same_thread": False},
)

_TestSessionLocal = async_sessionmaker(
    bind=_test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


def _adapt_metadata_for_sqlite():
    """Replace PostgreSQL-specific types with SQLite-compatible equivalents."""
    from sqlalchemy import JSON, String, LargeBinary
    for table in Base.metadata.tables.values():
        for col in table.columns:
            type_name = type(col.type).__name__
            if type_name == "JSONB":
                col.type = JSON()
            elif type_name == "Vector":
                col.type = LargeBinary()
            elif type_name == "ARRAY":
                col.type = JSON()


@pytest_asyncio.fixture(autouse=True)
async def _setup_database():
    """Create all tables before each test, drop them after."""
    _adapt_metadata_for_sqlite()
    try:
        async with _test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception:
        pass  # Some tests don't need DB
    yield
    try:
        async with _test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
    except Exception:
        pass


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide a clean async session that rolls back after each test."""
    async with _TestSessionLocal() as session:
        yield session


# ---------------------------------------------------------------------------
# FastAPI test client
# ---------------------------------------------------------------------------


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """HTTP client wired to the FastAPI app with the test DB session."""
    from app.main import create_app
    from app.api.deps import get_db

    app = create_app()

    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------


def _make_access_token(user_id: uuid.UUID, **extra) -> str:
    """Create a signed JWT access token for tests."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "exp": now + timedelta(minutes=30),
        "iat": now,
        "type": "access",
        **extra,
    }
    return jwt.encode(payload, _TEST_SECRET, algorithm=_TEST_ALGORITHM)


def _make_refresh_token(user_id: uuid.UUID, **extra) -> str:
    """Create a signed JWT refresh token for tests."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "exp": now + timedelta(days=7),
        "iat": now,
        "type": "refresh",
        **extra,
    }
    return jwt.encode(payload, _TEST_SECRET, algorithm=_TEST_ALGORITHM)


@pytest_asyncio.fixture
async def test_tenant(db_session: AsyncSession) -> Tenant:
    """Create a default test tenant."""
    tenant = Tenant(
        name="Test Org",
        slug="test-org",
        plan="free",
        is_active=True,
    )
    db_session.add(tenant)
    await db_session.flush()
    return tenant


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession, test_tenant: Tenant) -> User:
    """Create a test user with a known password hash."""
    from app.core.security import hash_password

    user = User(
        tenant_id=test_tenant.id,
        email="test@example.com",
        full_name="Test User",
        hashed_password=hash_password("Str0ngP@ssw0rd"),
        role=UserRole.OWNER,
        is_active=True,
    )
    db_session.add(user)
    await db_session.flush()
    return user


@pytest_asyncio.fixture
async def auth_headers(test_user: User) -> dict[str, str]:
    """Return Authorization headers with a valid access token."""
    token = _make_access_token(test_user.id)
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# Factory fixtures
# ---------------------------------------------------------------------------


@pytest_asyncio.fixture
async def make_intelligence_item(db_session: AsyncSession, test_tenant: Tenant):
    """Factory fixture: create IntelligenceItem instances."""

    async def _factory(**overrides) -> IntelligenceItem:
        defaults = {
            "tenant_id": test_tenant.id,
            "title": "Quantum Breakthrough in Error Correction",
            "source_url": "https://example.com/article",
            "content_type": "article",
            "status": IntelligenceStatus.PENDING,
        }
        defaults.update(overrides)
        item = IntelligenceItem(**defaults)
        db_session.add(item)
        await db_session.flush()
        return item

    return _factory


@pytest_asyncio.fixture
async def make_content_output(db_session: AsyncSession, test_tenant: Tenant):
    """Factory fixture: create ContentOutput instances."""

    async def _factory(item_id: uuid.UUID, **overrides) -> ContentOutput:
        defaults = {
            "tenant_id": test_tenant.id,
            "item_id": item_id,
            "output_type": "blog",
            "title": "Generated Blog Post",
            "content": "Some generated content body.",
            "status": OutputStatus.DRAFT,
        }
        defaults.update(overrides)
        output = ContentOutput(**defaults)
        db_session.add(output)
        await db_session.flush()
        return output

    return _factory


@pytest_asyncio.fixture
async def make_job(db_session: AsyncSession, test_tenant: Tenant):
    """Factory fixture: create Job instances."""

    async def _factory(**overrides) -> Job:
        defaults = {
            "tenant_id": test_tenant.id,
            "job_type": "file_ingest",
            "status": JobStatus.QUEUED,
            "input_data": {"filename": "test.pdf"},
            "progress": 0,
        }
        defaults.update(overrides)
        job = Job(**defaults)
        db_session.add(job)
        await db_session.flush()
        return job

    return _factory
