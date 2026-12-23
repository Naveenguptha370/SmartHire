"""Unit tests for WebhookDispatcherService."""

from __future__ import annotations

from datetime import datetime, timezone

from smarthire_enterprise.services.enterprise.webhooks import WebhookDispatcherService


def test_webhook_signing_and_exponential_backoff() -> None:
    svc = WebhookDispatcherService()
    sub = svc.register_subscription("t1", "https://hooks.acme.dev/smarthire", ("application.hired",))

    queued = svc.enqueue_event("t1", "application.hired", {"application_id": "app_1"})
    assert len(queued) == 1
    dlv = queued[0]
    assert svc.verify_signature(sub.secret, dlv.payload_json, dlv.signature) is True

    now = datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)
    svc.record_attempt(dlv.id, succeeded=False, error="503 Service Unavailable", now=now)
    assert dlv.status == "RETRYING"
    assert dlv.next_retry_at is not None

    for _ in range(4):
        svc.record_attempt(dlv.id, succeeded=False, error="503", now=now)
    assert dlv.status == "DEAD_LETTER"
