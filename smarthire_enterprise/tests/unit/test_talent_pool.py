"""Unit tests for TalentPoolService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import ConflictError
from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.models.enums import AvailabilityStatus
from smarthire_enterprise.services.candidate.talent_pool import (
    CandidateSearchCriteria,
    TalentPoolService,
)


def test_talent_pool_crud_and_search() -> None:
    svc = TalentPoolService()
    pool = svc.create_pool("Senior Python Bench", owner_id="rec_1", tags=["backend", "python"])
    svc.add_candidate(pool.id, "cnd_1")
    svc.add_candidate(pool.id, "cnd_1")
    assert pool.candidate_ids == ["cnd_1"]

    with pytest.raises(ConflictError):
        svc.create_pool("senior python bench", owner_id="rec_1")

    c1 = CandidateProfile(
        user_id="u1",
        full_name="Alex",
        email="alex@dev.io",
        experience_years=6.0,
        expected_salary=140000,
        availability=AvailabilityStatus.IMMEDIATE,
        location="Austin, TX",
        skills=[CandidateSkill(name="py"), CandidateSkill(name="FastAPI")],
        tags=["backend"],
    )
    c2 = CandidateProfile(
        user_id="u2",
        full_name="Bob",
        email="bob@dev.io",
        experience_years=2.0,
        expected_salary=95000,
        availability=AvailabilityStatus.ONE_MONTH,
        location="Boston, MA",
        skills=[CandidateSkill(name="Java")],
    )

    criteria = CandidateSearchCriteria(
        required_skills=("Python",),
        min_experience_years=5.0,
        max_expected_salary=150000,
        availabilities=(AvailabilityStatus.IMMEDIATE,),
    )
    saved = svc.save_search("Immediate Python Seniors", "rec_1", criteria)
    hits = svc.run_saved_search(saved.id, [c1, c2])
    assert [h.full_name for h in hits] == ["Alex"]


def test_referral_registration_and_duplicate_guard() -> None:
    svc = TalentPoolService()
    ref = svc.register_referral("cnd_1", "usr_emp", job_id="job_1", endorsement_note="Strong engineer")
    assert ref.bonus_eligible is True
    assert len(svc.list_referrals_for_candidate("cnd_1")) == 1

    with pytest.raises(ConflictError):
        svc.register_referral("cnd_1", "usr_other", job_id="job_1")
