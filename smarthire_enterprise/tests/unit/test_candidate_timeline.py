"""Unit tests for CandidateTimelineService."""

from __future__ import annotations

from datetime import date

from smarthire_enterprise.models.candidate import CandidateProfile, EducationRecord, WorkExperience
from smarthire_enterprise.services.candidate.timeline import CandidateTimelineService


def test_overlap_deduplication_and_gaps() -> None:
    svc = CandidateTimelineService()
    ref = date(2025, 1, 1)
    exps = [
        WorkExperience(
            company="Alpha",
            title="Junior Developer",
            start_date=date(2020, 1, 1),
            end_date=date(2022, 1, 1),
        ),
        WorkExperience(
            company="Beta",
            title="Consultant",
            start_date=date(2021, 7, 1),
            end_date=date(2022, 7, 1),
        ),
        WorkExperience(
            company="Gamma",
            title="Senior Software Engineer",
            start_date=date(2023, 2, 1),
            is_current=True,
        ),
    ]
    months, years = svc.calculate_total_experience(exps, reference_date=ref)
    # 2020-01 to 2022-07 = 30 months; 2023-02 to 2025-01 = 23 months -> 53 months
    assert months == 53
    assert years == round(53 / 12.0, 2)
    assert svc.count_overlaps(exps, reference_date=ref) == 1

    gaps = svc.detect_employment_gaps(exps, min_gap_months=3, reference_date=ref)
    assert len(gaps) == 1
    assert gaps[0].duration_months == 7
    assert gaps[0].is_significant is True


def test_career_progression_and_job_hopping() -> None:
    svc = CandidateTimelineService()
    ref = date(2025, 1, 1)
    profile = CandidateProfile(
        user_id="usr_2",
        full_name="Sam Hopper",
        email="sam@example.com",
        experiences=[
            WorkExperience(company="Co1", title="Engineer", start_date=date(2022, 1, 1), end_date=date(2022, 8, 1)),
            WorkExperience(company="Co2", title="Engineer", start_date=date(2022, 9, 1), end_date=date(2023, 4, 1)),
            WorkExperience(company="Co3", title="Senior Engineer", start_date=date(2023, 5, 1), end_date=date(2023, 11, 1)),
        ],
        education=[
            EducationRecord(institution="State U", degree="BS", start_year=2017, end_year=2021)
        ],
    )
    prog = svc.analyze_progression(profile, reference_date=ref)
    assert prog.unique_companies == 3
    assert prog.inferred_seniority == "SENIOR_LEAD"
    assert prog.job_hopping_flag is True

    warnings = svc.validate_timeline_consistency(profile.experiences, profile.education)
    assert warnings == []
