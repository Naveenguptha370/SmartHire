"""Unit tests for InterviewReminderService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.models.enums import InterviewStatus
from smarthire_enterprise.models.interview import InterviewSession
from smarthire_enterprise.services.interviews.reminders import InterviewReminderService


def test_reminder_queue_and_no_show() -> None:
    svc = InterviewReminderService()
    start = datetime(2026, 7, 20, 15, 0, tzinfo=timezone.utc)
    sess = InterviewSession(
        application_id="app_1",
        job_id="job_1",
        candidate_id="cnd_1",
        interviewer_ids=["iv_1"],
        scheduled_start_utc=start,
        scheduled_end_utc=start + timedelta(minutes=45),
    )

    rems = svc.schedule_default_reminders(sess, offsets_minutes=(1440, 60))
    assert len(rems) == 4  # 2 offsets * 2 participants

    due_early = svc.get_due_reminders(start - timedelta(hours=25))
    assert len(due_early) == 0

    due_24h = svc.get_due_reminders(start - timedelta(hours=23))
    assert len(due_24h) == 2
    for r in due_24h:
        svc.mark_sent(r.id)

    cancelled = svc.cancel_for_session(sess.id)
    assert cancelled == 2

    svc.mark_no_show(sess, reason="Candidate absent")
    assert sess.status == InterviewStatus.NO_SHOW
