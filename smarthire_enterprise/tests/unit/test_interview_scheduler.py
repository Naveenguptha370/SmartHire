"""Unit tests for InterviewSchedulerService."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from smarthire_enterprise.core.exceptions import ConflictError
from smarthire_enterprise.models.enums import InterviewStatus
from smarthire_enterprise.models.interview import AvailabilitySlot
from smarthire_enterprise.services.interviews.scheduler import InterviewSchedulerService


def test_find_common_slots_and_conflict_detection() -> None:
    svc = InterviewSchedulerService()
    cand_slots = [
        AvailabilitySlot(
            owner_id="cnd_1",
            start_utc=datetime(2026, 7, 10, 14, 0, tzinfo=timezone.utc),
            end_utc=datetime(2026, 7, 10, 17, 0, tzinfo=timezone.utc),
        )
    ]
    iv1_slots = [
        AvailabilitySlot(
            owner_id="ivr_1",
            start_utc=datetime(2026, 7, 10, 15, 0, tzinfo=timezone.utc),
            end_utc=datetime(2026, 7, 10, 16, 30, tzinfo=timezone.utc),
        )
    ]
    iv2_slots = [
        AvailabilitySlot(
            owner_id="ivr_2",
            start_utc=datetime(2026, 7, 10, 15, 15, tzinfo=timezone.utc),
            end_utc=datetime(2026, 7, 10, 16, 15, tzinfo=timezone.utc),
        )
    ]
    common = svc.find_common_slots(cand_slots, [iv1_slots, iv2_slots], duration_minutes=45, step_minutes=15)
    assert len(common) == 2
    assert common[0][0] == datetime(2026, 7, 10, 15, 15, tzinfo=timezone.utc)

    s1 = svc.schedule_interview(
        application_id="app_1",
        job_id="job_1",
        candidate_id="cnd_1",
        interviewer_ids=["ivr_1", "ivr_2"],
        start_utc=common[0][0],
        end_utc=common[0][1],
    )
    assert s1.status == InterviewStatus.SCHEDULED

    with pytest.raises(ConflictError):
        svc.schedule_interview(
            application_id="app_2",
            job_id="job_1",
            candidate_id="cnd_2",
            interviewer_ids=["ivr_1"],
            start_utc=common[0][0],
            end_utc=common[0][1],
        )

    svc.cancel_interview(s1.id, "Candidate withdrew")
    assert s1.status == InterviewStatus.CANCELLED
