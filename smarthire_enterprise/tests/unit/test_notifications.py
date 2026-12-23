"""Unit tests for NotificationDispatcherService and DigestBuilderService."""

from __future__ import annotations

from smarthire_enterprise.models.enums import NotificationType
from smarthire_enterprise.services.notifications.digest_builder import DigestBuilderService
from smarthire_enterprise.services.notifications.dispatcher import NotificationDispatcherService


def test_notification_dispatch_dedup_slack_and_digest() -> None:
    svc = NotificationDispatcherService()
    n1 = svc.send(
        recipient_id="u1",
        notification_type=NotificationType.INTERVIEW_SCHEDULED,
        title="Interview Scheduled",
        body="System Design at 15:00 UTC",
        priority="HIGH",
        dedup_key="int_1_sched",
    )
    dup = svc.send(
        recipient_id="u1",
        notification_type=NotificationType.INTERVIEW_SCHEDULED,
        title="Interview Scheduled",
        body="Duplicate",
        dedup_key="int_1_sched",
    )
    assert n1 is not None and dup is None

    slack = svc.to_slack_block_kit(n1)
    assert slack["blocks"][0]["text"]["text"] == "Interview Scheduled"

    unread = svc.list_for_user("u1", unread_only=True)
    md = DigestBuilderService.build_markdown_digest("Alex", unread)
    assert "Interview Scheduled" in md
    assert svc.mark_all_read("u1") == 1
    assert svc.list_for_user("u1", unread_only=True) == []
