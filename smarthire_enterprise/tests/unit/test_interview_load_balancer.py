"""Unit tests for InterviewerLoadBalancer."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from smarthire_enterprise.core.exceptions import ValidationError
from smarthire_enterprise.models.interview import InterviewerProfile, InterviewSession
from smarthire_enterprise.services.interviews.load_balancer import InterviewerLoadBalancer


def test_interviewer_load_balancing_and_shadow_pairing() -> None:
    lb = InterviewerLoadBalancer()
    iv1 = InterviewerProfile(user_id="iv_1", competencies=["python", "system_design"], max_interviews_per_week=2)
    iv2 = InterviewerProfile(user_id="iv_2", competencies=["python"], max_interviews_per_week=3)
    iv3 = InterviewerProfile(user_id="iv_3", competencies=["frontend"], is_shadow_eligible=True, is_calibrated=False)

    t0 = datetime(2026, 7, 1, 10, 0, tzinfo=timezone.utc)
    t1 = datetime(2026, 7, 1, 11, 0, tzinfo=timezone.utc)
    sessions = [
        InterviewSession(
            application_id="a1", job_id="j1", candidate_id="c1",
            interviewer_ids=["iv_1"], scheduled_start_utc=t0, scheduled_end_utc=t1,
        )
    ]

    rec = lb.select_panel([iv1, iv2, iv3], sessions, required_competency="python", include_shadow=True)
    assert rec.lead_interviewer_id == "iv_2"
    assert rec.lead_weekly_load == 0
    assert rec.shadow_interviewer_id == "iv_1"

    with pytest.raises(ValidationError):
        lb.select_panel([iv1], sessions, required_competency="rust")
