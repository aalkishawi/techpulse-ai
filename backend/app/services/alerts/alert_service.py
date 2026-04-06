"""
Alert and Notification Service.
Handles breakthrough alerts, digest notifications, and multi-channel delivery.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class AlertType(str, Enum):
    BREAKTHROUGH = "breakthrough"
    DIGEST = "digest"
    SYSTEM = "system"
    CUSTOM = "custom"


class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DeliveryChannel(str, Enum):
    IN_APP = "in_app"
    EMAIL = "email"
    WEBHOOK = "webhook"


@dataclass
class AlertPayload:
    alert_type: AlertType
    severity: AlertSeverity
    title: str
    message: str
    tenant_id: str
    item_id: str | None = None
    channels: list[DeliveryChannel] | None = None
    metadata: dict[str, Any] | None = None


class AlertService:
    """Manages alert creation, delivery, and tracking."""

    def __init__(self, email_sender: EmailSender | None = None):
        self.email_sender = email_sender

    def compute_severity(self, overall_score: float, is_breakthrough: bool) -> AlertSeverity:
        """Determine alert severity based on analysis scores."""
        if is_breakthrough and overall_score >= 85:
            return AlertSeverity.CRITICAL
        if overall_score >= 75:
            return AlertSeverity.HIGH
        if overall_score >= 55:
            return AlertSeverity.MEDIUM
        return AlertSeverity.LOW

    async def send_alert(self, payload: AlertPayload) -> dict[str, Any]:
        """Send alert through configured channels."""
        channels = payload.channels or [DeliveryChannel.IN_APP]
        results: dict[str, Any] = {}

        for channel in channels:
            try:
                if channel == DeliveryChannel.IN_APP:
                    results["in_app"] = await self._send_in_app(payload)
                elif channel == DeliveryChannel.EMAIL:
                    results["email"] = await self._send_email(payload)
                elif channel == DeliveryChannel.WEBHOOK:
                    results["webhook"] = await self._send_webhook(payload)
            except Exception as e:
                logger.error(f"Failed to send alert via {channel}: {e}")
                results[channel.value] = {"error": str(e)}

        return results

    async def _send_in_app(self, payload: AlertPayload) -> dict[str, Any]:
        """Store alert for in-app notification display."""
        # In production, this stores to DB and pushes via WebSocket
        logger.info(f"In-app alert: [{payload.severity.value}] {payload.title}")
        return {"status": "queued", "channel": "in_app"}

    async def _send_email(self, payload: AlertPayload) -> dict[str, Any]:
        """Send alert via email."""
        if not self.email_sender:
            logger.warning("Email sender not configured")
            return {"status": "skipped", "reason": "no_email_sender"}

        subject = f"[TechPulse {payload.severity.value.upper()}] {payload.title}"
        return await self.email_sender.send(
            subject=subject,
            body=payload.message,
            tenant_id=payload.tenant_id,
        )

    async def _send_webhook(self, payload: AlertPayload) -> dict[str, Any]:
        """Send alert to configured webhook URL."""
        import httpx

        # Webhook URL would be stored in tenant settings
        webhook_url = (payload.metadata or {}).get("webhook_url")
        if not webhook_url:
            return {"status": "skipped", "reason": "no_webhook_url"}

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                webhook_url,
                json={
                    "type": payload.alert_type.value,
                    "severity": payload.severity.value,
                    "title": payload.title,
                    "message": payload.message,
                    "item_id": payload.item_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                },
            )
            return {"status": "sent", "http_status": response.status_code}


class EmailSender:
    """Email delivery via SMTP or SendGrid."""

    def __init__(
        self,
        smtp_host: str = "",
        smtp_port: int = 587,
        smtp_user: str = "",
        smtp_password: str = "",
        from_email: str = "alerts@techpulse.ai",
        sendgrid_api_key: str = "",
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_email = from_email
        self.sendgrid_api_key = sendgrid_api_key

    async def send(
        self,
        subject: str,
        body: str,
        tenant_id: str,
        to_email: str = "",
    ) -> dict[str, Any]:
        """Send an email. Uses SendGrid if configured, falls back to SMTP."""
        if self.sendgrid_api_key:
            return await self._send_sendgrid(subject, body, to_email)
        if self.smtp_host:
            return await self._send_smtp(subject, body, to_email)
        logger.warning("No email provider configured")
        return {"status": "skipped", "reason": "no_email_provider"}

    async def _send_sendgrid(self, subject: str, body: str, to_email: str) -> dict[str, Any]:
        """Send via SendGrid API."""
        import httpx

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.sendgrid.com/v3/mail/send",
                headers={
                    "Authorization": f"Bearer {self.sendgrid_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "personalizations": [{"to": [{"email": to_email}]}],
                    "from": {"email": self.from_email, "name": "TechPulse AI"},
                    "subject": subject,
                    "content": [{"type": "text/html", "value": body}],
                },
            )
            return {"status": "sent", "http_status": response.status_code}

    async def _send_smtp(self, subject: str, body: str, to_email: str) -> dict[str, Any]:
        """Send via SMTP."""
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.from_email
        msg["To"] = to_email
        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
            server.starttls()
            if self.smtp_user:
                server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)

        return {"status": "sent", "via": "smtp"}
