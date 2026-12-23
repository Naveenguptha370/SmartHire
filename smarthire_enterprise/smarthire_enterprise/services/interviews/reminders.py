"""Interview reminder scheduling queue, dispatch tracking, and no-show handling."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.models.enums import InterviewStatus
from smarthire_enterprise.models.interview import InterviewSession


@dataclass
class InterviewReminder:
    """Scheduled notification reminder for an upcoming interview."""

    session_id: str
    recipient_id: str
    send_at_utc: datetime
    offset_label: str
    channel: str = "email"
    id: str = field(default_factory=lambda: generate_id("rem"))
    sent: bool = False
    cancelled: bool = False
    sent_at_utc: datetime | None = None


class InterviewReminderService:
    """Manages pre-interview reminder queues and post-interview no-show tracking."""

    def __init__(self) -> None:
        self._reminders: dict[str, InterviewReminder] = {}

    def schedule_default_reminders(
        self,
        session: InterviewSession,
        *,
        offsets_minutes: tuple[int, ...] = (1440, 60),
    ) -> list[InterviewReminder]:
        """Create reminders (e.g. 24h and 1h prior) for candidate and all interviewers."""
        recipients = [session.candidate_id, *session.interviewer_ids]
        created: list[InterviewReminder] = []
        for minutes in offsets_minutes:
            send_at = session.scheduled_start_utc - timedelta(minutes=minutes)
            label = f"-{minutes}m"
            for rid in recipients:
                rem = InterviewReminder(
                    session_id=session.id,
                    recipient_id=rid,
                    send_at_utc=send_at,
                    offset_label=label,
                )
                self._reminders[rem.id] = rem
                created.append(rem)
        return created

    def get_due_reminders(self, now: datetime | None = None) -> list[InterviewReminder]:
        """Return all unsent, uncancelled reminders due on or before `now`."""
        ts = now or datetime.now(timezone.utc)
        return [
            r
            for r in self._reminders.values()
            if not r.sent and not r.cancelled and r.send_at_utc <= ts
        ]

    def mark_sent(self, reminder_id: str, now: datetime | None = None) -> InterviewReminder:
        """Mark a reminder as dispatched."""
        rem = self._reminders[reminder_id]
        rem.sent = True
        rem.sent_at_utc = now or datetime.now(timezone.utc)
        return rem

    def cancel_for_session(self, session_id: str) -> int:
        """Cancel all pending reminders for a cancelled or rescheduled interview."""
        count = 0
        for rem in self._reminders.values():
            if rem.session_id == session_id and not rem.sent and not rem.cancelled:
                rem.cancelled = True
                count += 1
        return count

    @staticmethod
    def mark_no_show(session: InterviewSession, *, reason: str = "Participant did not join") -> InterviewSession:
        """Transition a scheduled/confirmed interview to NO_SHOW."""
        session.status = InterviewStatus.NO_SHOW
        session.notes = f"{session.notes}\nNO_SHOW: {reason}".strip()
        session.bump_version()
        session.touch()
        return session
