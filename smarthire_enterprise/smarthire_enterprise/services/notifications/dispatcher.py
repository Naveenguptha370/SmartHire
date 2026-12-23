"""Multi-channel notification routing, deduplication, and Slack/Teams payload builders."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.models.enums import NotificationType


@dataclass
class NotificationItem:
    """In-app or outbound notification record."""

    recipient_id: str
    notification_type: NotificationType
    title: str
    body: str
    priority: str = "NORMAL"  # LOW | NORMAL | HIGH | URGENT
    dedup_key: str = ""
    id: str = field(default_factory=lambda: generate_id("ntf"))
    is_read: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class NotificationDispatcherService:
    """Dispatches, deduplicates, and formats multi-channel notifications."""

    def __init__(self) -> None:
        self._items: dict[str, NotificationItem] = {}
        self._dedup_seen: set[str] = set()

    def send(
        self,
        *,
        recipient_id: str,
        notification_type: NotificationType,
        title: str,
        body: str,
        priority: str = "NORMAL",
        dedup_key: str = "",
    ) -> NotificationItem | None:
        """Create a notification unless dedup_key was already dispatched."""
        if dedup_key:
            composite = f"{recipient_id}:{dedup_key}"
            if composite in self._dedup_seen:
                return None
            self._dedup_seen.add(composite)

        item = NotificationItem(
            recipient_id=recipient_id,
            notification_type=notification_type,
            title=title,
            body=body,
            priority=priority,
            dedup_key=dedup_key,
        )
        self._items[item.id] = item
        return item

    def list_for_user(self, recipient_id: str, *, unread_only: bool = False) -> list[NotificationItem]:
        """Return notifications for a user sorted newest-first."""
        items = [
            n
            for n in self._items.values()
            if n.recipient_id == recipient_id and (not unread_only or not n.is_read)
        ]
        items.sort(key=lambda n: n.created_at, reverse=True)
        return items

    def mark_read(self, notification_id: str) -> None:
        if notification_id in self._items:
            self._items[notification_id].is_read = True

    def mark_all_read(self, recipient_id: str) -> int:
        count = 0
        for item in self._items.values():
            if item.recipient_id == recipient_id and not item.is_read:
                item.is_read = True
                count += 1
        return count

    @staticmethod
    def to_slack_block_kit(item: NotificationItem) -> dict:
        """Format a notification into a Slack Block Kit webhook payload."""
        return {
            "text": f"[{item.priority}] {item.title}",
            "blocks": [
                {"type": "header", "text": {"type": "plain_text", "text": item.title}},
                {"type": "section", "text": {"type": "mrkdwn", "text": item.body}},
                {
                    "type": "context",
                    "elements": [
                        {"type": "mrkdwn", "text": f"Type: `{item.notification_type.value}` | Priority: `{item.priority}`"}
                    ],
                },
            ],
        }
