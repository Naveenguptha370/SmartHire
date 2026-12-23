"""HMAC-SHA256 signed webhook dispatcher with exponential backoff retries."""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.services.security.sanitizer import InputSanitizer


@dataclass
class WebhookSubscription:
    """Registered outbound webhook endpoint for a tenant."""

    tenant_id: str
    url: str
    events: tuple[str, ...]
    secret: str = field(default_factory=lambda: f"whsec_{secrets.token_hex(16)}")
    id: str = field(default_factory=lambda: generate_id("whk"))
    is_active: bool = True


@dataclass
class WebhookDelivery:
    """Delivery attempt record with signature and retry state."""

    subscription_id: str
    event_type: str
    payload_json: str
    signature: str
    id: str = field(default_factory=lambda: generate_id("dlv"))
    attempt_count: int = 0
    status: str = "PENDING"  # PENDING | DELIVERED | RETRYING | DEAD_LETTER
    next_retry_at: datetime | None = None
    last_error: str = ""


class WebhookDispatcherService:
    """Manages webhook subscriptions, HMAC-SHA256 signing, and retry backoff."""

    MAX_ATTEMPTS: int = 5

    def __init__(self) -> None:
        self._subscriptions: dict[str, WebhookSubscription] = {}
        self._deliveries: dict[str, WebhookDelivery] = {}

    def register_subscription(
        self,
        tenant_id: str,
        url: str,
        events: tuple[str, ...],
    ) -> WebhookSubscription:
        """Validate URL and register an outbound webhook subscription."""
        safe_url = InputSanitizer.validate_http_url(url)
        sub = WebhookSubscription(tenant_id=tenant_id, url=safe_url, events=events)
        self._subscriptions[sub.id] = sub
        return sub

    @staticmethod
    def sign_payload(secret: str, payload_json: str) -> str:
        """Compute `sha256=<hex>` HMAC signature over canonical JSON payload."""
        digest = hmac.new(
            secret.encode("utf-8"),
            payload_json.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"sha256={digest}"

    @classmethod
    def verify_signature(cls, secret: str, payload_json: str, signature: str) -> bool:
        """Constant-time verification of an incoming webhook signature."""
        expected = cls.sign_payload(secret, payload_json)
        return hmac.compare_digest(expected, signature)

    def enqueue_event(
        self,
        tenant_id: str,
        event_type: str,
        data: dict[str, Any],
    ) -> list[WebhookDelivery]:
        """Queue signed deliveries for all active tenant subscriptions matching event_type."""
        payload_json = json.dumps(
            {"event": event_type, "tenant_id": tenant_id, "data": data},
            sort_keys=True,
            separators=(",", ":"),
        )
        queued: list[WebhookDelivery] = []
        for sub in self._subscriptions.values():
            if not sub.is_active or sub.tenant_id != tenant_id:
                continue
            if "*" not in sub.events and event_type not in sub.events:
                continue
            sig = self.sign_payload(sub.secret, payload_json)
            dlv = WebhookDelivery(
                subscription_id=sub.id,
                event_type=event_type,
                payload_json=payload_json,
                signature=sig,
            )
            self._deliveries[dlv.id] = dlv
            queued.append(dlv)
        return queued

    def record_attempt(
        self,
        delivery_id: str,
        *,
        succeeded: bool,
        error: str = "",
        now: datetime | None = None,
    ) -> WebhookDelivery:
        """Record delivery attempt outcome and schedule exponential backoff if failed."""
        if delivery_id not in self._deliveries:
            raise NotFoundError(f"WebhookDelivery {delivery_id} not found")
        dlv = self._deliveries[delivery_id]
        ts = now or datetime.now(timezone.utc)
        dlv.attempt_count += 1

        if succeeded:
            dlv.status = "DELIVERED"
            dlv.next_retry_at = None
            dlv.last_error = ""
        elif dlv.attempt_count >= self.MAX_ATTEMPTS:
            dlv.status = "DEAD_LETTER"
            dlv.next_retry_at = None
            dlv.last_error = error
        else:
            backoff_seconds = 30 * (2 ** (dlv.attempt_count - 1))
            dlv.status = "RETRYING"
            dlv.next_retry_at = ts + timedelta(seconds=backoff_seconds)
            dlv.last_error = error
        return dlv
