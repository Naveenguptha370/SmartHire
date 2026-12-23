"""Unit tests for ICSInviteGenerator."""

from __future__ import annotations

from datetime import datetime, timezone

from smarthire_enterprise.models.enums import InterviewMode
from smarthire_enterprise.models.interview import InterviewSession
from smarthire_enterprise.services.interviews.calendar_ics import ICSInviteGenerator


def test_ics_invite_and_cancellation() -> None:
    gen = ICSInviteGenerator()
    sess = InterviewSession(
        application_id="app_1",
        job_id="job_1",
        candidate_id="cnd_1",
        interviewer_ids=["iv_1"],
        mode=InterviewMode.VIDEO,
        title="System Design Interview",
        scheduled_start_utc=datetime(2026, 7, 15, 16, 0, tzinfo=timezone.utc),
        scheduled_end_utc=datetime(2026, 7, 15, 17, 0, tzinfo=timezone.utc),
        meeting_link="https://meet.smarthire.dev/room-1",
    )

    ics = gen.generate_invite(sess, attendee_emails=["alex@dev.io", "iv@company.dev"])
    assert "BEGIN:VCALENDAR" in ics
    assert "METHOD:REQUEST" in ics
    assert "DTSTART:20260715T160000Z" in ics
    assert "ATTENDEE;RSVP=TRUE;PARTSTAT=NEEDS-ACTION:mailto:alex@dev.io" in ics
    assert "BEGIN:VALARM" in ics

    cancel_ics = gen.generate_invite(sess, method="CANCEL")
    assert "METHOD:CANCEL" in cancel_ics
    assert "STATUS:CANCELLED" in cancel_ics
    assert "BEGIN:VALARM" not in cancel_ics
