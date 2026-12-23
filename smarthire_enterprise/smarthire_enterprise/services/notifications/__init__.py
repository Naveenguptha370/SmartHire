"""Multi-channel notification dispatcher and daily/weekly digest builder."""

from smarthire_enterprise.services.notifications.digest_builder import DigestBuilderService
from smarthire_enterprise.services.notifications.dispatcher import (
    NotificationDispatcherService,
    NotificationItem,
)

__all__ = [
    "NotificationDispatcherService",
    "NotificationItem",
    "DigestBuilderService",
]
