"""Unit tests for ScorecardService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import AuthorizationError, ConflictError
from smarthire_enterprise.models.interview import InterviewScorecard
from smarthire_enterprise.services.interviews.scorecards import ScorecardService


def test_blind_feedback_and_panel_consensus() -> None:
    svc = ScorecardService()
    c1 = InterviewScorecard(
        interview_id="int_1", application_id="app_1", interviewer_id="iv_1",
        rubric_id="rub_1", recommendation="STRONG_HIRE",
    )
    c2 = InterviewScorecard(
        interview_id="int_2", application_id="app_1", interviewer_id="iv_2",
        rubric_id="rub_1", recommendation="HIRE",
    )
    svc.submit_scorecard(c1)

    with pytest.raises(ConflictError):
        svc.submit_scorecard(c1)

    with pytest.raises(AuthorizationError):
        svc.list_peer_scorecards("app_1", "iv_2")

    svc.submit_scorecard(c2)
    peers = svc.list_peer_scorecards("app_1", "iv_2")
    assert len(peers) == 2

    consensus = svc.compute_consensus("app_1")
    assert consensus.consensus_decision == "STRONG_HIRE"
    assert consensus.has_strong_no_hire_veto is False
