"""Custom middleware: tenant context injection, request logging."""

from __future__ import annotations

import time
import uuid
from typing import Callable

import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

logger = structlog.get_logger(__name__)


# ---------------------------------------------------------------------------
# Request logging middleware
# ---------------------------------------------------------------------------


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log every request with method, path, status, and duration."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = request.headers.get("X-Request-Id", str(uuid.uuid4()))
        request.state.request_id = request_id

        start = time.perf_counter()
        response: Response | None = None
        try:
            response = await call_next(request)
            return response
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            status_code = response.status_code if response else 500
            await logger.ainfo(
                "request_completed",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status=status_code,
                duration_ms=duration_ms,
                client=request.client.host if request.client else None,
            )


# ---------------------------------------------------------------------------
# Tenant context middleware
# ---------------------------------------------------------------------------


class TenantContextMiddleware(BaseHTTPMiddleware):
    """Extract tenant context from the JWT or header and attach to request state.

    This does *not* enforce authentication — that is the job of the
    ``get_current_user`` dependency. Instead it makes ``request.state.tenant_id``
    available for logging, audit trails, and row-level security helpers even
    before the route handler runs.
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        tenant_id: uuid.UUID | None = None

        # 1. Try explicit header
        header_value = request.headers.get("X-Tenant-Id")
        if header_value:
            try:
                tenant_id = uuid.UUID(header_value)
            except ValueError:
                pass  # invalid header ignored; auth dependency will reject later

        # 2. Fall back to JWT claim (peek without full validation)
        if tenant_id is None:
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                try:
                    from app.core.security import decode_token

                    payload = decode_token(auth_header.removeprefix("Bearer ").strip())
                    tenant_id = uuid.UUID(payload.tenant_id)
                except Exception:
                    pass  # token invalid — let the auth layer handle it

        request.state.tenant_id = tenant_id

        response = await call_next(request)
        return response


# ---------------------------------------------------------------------------
# Factory helper
# ---------------------------------------------------------------------------


def register_middleware(app) -> None:  # noqa: ANN001 — FastAPI app type
    """Register all custom middleware on the FastAPI app.

    Order matters: outermost middleware runs first. We want logging to wrap
    everything, then tenant extraction.
    """
    app.add_middleware(TenantContextMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
