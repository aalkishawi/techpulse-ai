"""WebSocket endpoint for real-time updates (job progress, alerts, research signals)."""
from __future__ import annotations

import asyncio
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, Query
from jose import JWTError, jwt

from app.core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()

settings = get_settings()


class ConnectionManager:
    """Manages WebSocket connections per tenant."""

    def __init__(self):
        # tenant_id -> set of active connections
        self._connections: dict[str, set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, tenant_id: str):
        await websocket.accept()
        if tenant_id not in self._connections:
            self._connections[tenant_id] = set()
        self._connections[tenant_id].add(websocket)
        logger.info(f"WebSocket connected: tenant={tenant_id}, total={len(self._connections[tenant_id])}")

    def disconnect(self, websocket: WebSocket, tenant_id: str):
        if tenant_id in self._connections:
            self._connections[tenant_id].discard(websocket)
            if not self._connections[tenant_id]:
                del self._connections[tenant_id]
        logger.info(f"WebSocket disconnected: tenant={tenant_id}")

    async def send_to_tenant(self, tenant_id: str, message: dict[str, Any]):
        """Broadcast a message to all connections for a tenant."""
        connections = self._connections.get(tenant_id, set())
        dead = set()
        for ws in connections:
            try:
                await ws.send_json(message)
            except Exception:
                dead.add(ws)
        for ws in dead:
            connections.discard(ws)

    async def send_to_all(self, message: dict[str, Any]):
        """Broadcast to all connected tenants."""
        for tenant_id in list(self._connections.keys()):
            await self.send_to_tenant(tenant_id, message)

    @property
    def active_connections(self) -> int:
        return sum(len(conns) for conns in self._connections.values())


# Singleton connection manager
manager = ConnectionManager()


def _authenticate_ws_token(token: str) -> dict[str, Any] | None:
    """Validate JWT token from WebSocket query param."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return None


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
):
    """
    WebSocket endpoint for real-time updates.
    Connect with: ws://host/ws?token=<jwt_access_token>

    Events sent to client:
    - {"type": "job_progress", "job_id": "...", "progress": 50, "status": "running"}
    - {"type": "job_complete", "job_id": "...", "result": {...}}
    - {"type": "alert", "severity": "high", "title": "...", "message": "..."}
    - {"type": "research_update", "items_found": 5, "new_breakthroughs": 1}
    - {"type": "ping"}
    """
    # Authenticate
    payload = _authenticate_ws_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid token")
        return

    user_id = payload.get("sub", "")
    tenant_id = payload.get("tenant_id", "unknown")

    await manager.connect(websocket, tenant_id)

    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connected",
            "user_id": user_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        # Keep connection alive and handle client messages
        while True:
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                msg = json.loads(data)

                # Handle ping/pong
                if msg.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                elif msg.get("type") == "subscribe":
                    # Client can subscribe to specific channels
                    channel = msg.get("channel", "")
                    await websocket.send_json({"type": "subscribed", "channel": channel})

            except asyncio.TimeoutError:
                # Send keepalive ping
                try:
                    await websocket.send_json({"type": "ping"})
                except Exception:
                    break

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket, tenant_id)


# Helper functions for other services to push real-time updates

async def notify_job_progress(tenant_id: str, job_id: str, progress: int, status: str):
    """Push job progress update to tenant's WebSocket connections."""
    await manager.send_to_tenant(tenant_id, {
        "type": "job_progress",
        "job_id": job_id,
        "progress": progress,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


async def notify_job_complete(tenant_id: str, job_id: str, result: dict[str, Any]):
    """Push job completion notification."""
    await manager.send_to_tenant(tenant_id, {
        "type": "job_complete",
        "job_id": job_id,
        "result": result,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


async def notify_alert(tenant_id: str, severity: str, title: str, message: str):
    """Push real-time alert to tenant."""
    await manager.send_to_tenant(tenant_id, {
        "type": "alert",
        "severity": severity,
        "title": title,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


async def notify_research_update(tenant_id: str, items_found: int, breakthroughs: int):
    """Push research scan results."""
    await manager.send_to_tenant(tenant_id, {
        "type": "research_update",
        "items_found": items_found,
        "new_breakthroughs": breakthroughs,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })
