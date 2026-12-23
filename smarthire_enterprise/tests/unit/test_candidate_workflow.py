"""Unit tests for CandidateWorkflowService."""

from __future__ import annotations

from datetime import date

import pytest

from smarthire_enterprise.core.exceptions import WorkflowTransitionError
from smarthire_enterprise.models.candidate import (
    CandidateProfile,
    CandidateSkill,
    EducationRecord,
    WorkExperience,
)
from smarthire_enterprise.services.candidate.workflow import (
    CandidateLifecycleState,
    CandidateWorkflowService,
)


def test_profile_completeness_scoring() -> None:
    svc = CandidateWorkflowService()
    minimal = CandidateProfile(user_id="u1", full_name="Alex", email="alex@dev.io")
    rep_min = svc.compute_completeness(minimal)
    assert rep_min.score == 0
    assert rep_min.is_submission_ready is False
    assert len(rep_min.recommendations) == 7

    complete = CandidateProfile(
        user_id="u1",
        full_name="Alex Mercer",
        email="alex@dev.io",
        location="Austin, TX",
        headline="Senior Backend Engineer",
        bio="Building scalable distributed systems in Python and Go for 7 years.",
        skills=[CandidateSkill(name="Python"), CandidateSkill(name="FastAPI"), CandidateSkill(name="Docker")],
        experiences=[WorkExperience(company="TechNova", title="Senior Eng", start_date=date(2020, 1, 1), is_current=True)],
        education=[EducationRecord(institution="UT Austin", degree="BS CS", start_year=2014, end_year=2018)],
        github_url="https://github.com/alex",
        expected_salary=160000,
    )
    rep_full = svc.compute_completeness(complete)
    assert rep_full.score == 100
    assert rep_full.is_submission_ready is True
    assert rep_full.missing_sections == ()


def test_lifecycle_state_transitions() -> None:
    svc = CandidateWorkflowService()
    assert svc.get_state("cnd_1") == CandidateLifecycleState.PROSPECT

    svc.transition_state("cnd_1", CandidateLifecycleState.ACTIVE, "rec_1", reason="Verified profile")
    svc.transition_state("cnd_1", CandidateLifecycleState.IN_PROCESS, "rec_1")
    svc.transition_state("cnd_1", CandidateLifecycleState.OFFER_PENDING, "rec_1")
    svc.transition_state("cnd_1", CandidateLifecycleState.PLACED, "rec_1")
    assert len(svc.get_history("cnd_1")) == 4

    with pytest.raises(WorkflowTransitionError):
        svc.transition_state("cnd_1", CandidateLifecycleState.DO_NOT_CONTACT, "rec_1")
