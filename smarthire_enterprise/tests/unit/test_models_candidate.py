"""Unit tests for SmartHire Enterprise domain models and enums."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from smarthire_enterprise.models import (
    AvailabilityStatus,
    CandidateProfile,
    CandidateSkill,
    EducationRecord,
    EmploymentType,
    ProficiencyLevel,
    UserAccount,
    UserRole,
    UserSession,
    WorkExperience,
)


def test_user_account_lifecycle() -> None:
    user = UserAccount(
        email="alex@candidate.dev",
        full_name="Alex Mercer",
        role=UserRole.CANDIDATE,
    )
    assert user.id.startswith("usr_")
    assert user.is_active is True

    user.suspend()
    assert user.is_suspended is True
    assert user.is_active is False

    user.reactivate()
    assert user.is_suspended is False
    assert user.is_active is True

    user.record_login()
    assert user.last_login_at is not None


def test_user_session_revocation() -> None:
    session = UserSession(
        user_id="usr_1",
        refresh_token_jti="jti_abc",
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
    )
    assert session.revoked is False
    session.revoke()
    assert session.revoked is True
    assert session.revoked_at is not None


def test_candidate_profile_and_validations() -> None:
    skill = CandidateSkill(name="Python", proficiency=ProficiencyLevel.EXPERT, years_used=5.0)
    assert skill.canonical_name == "python"
    assert skill.proficiency.weight == 0.90

    exp = WorkExperience(
        company="TechNova",
        title="Senior Engineer",
        start_date=date(2021, 1, 1),
        is_current=True,
    )
    edu = EducationRecord(
        institution="MIT",
        degree="B.S. Computer Science",
        start_year=2016,
        end_year=2020,
        gpa=3.9,
    )
    profile = CandidateProfile(
        user_id="usr_1",
        full_name="Alex Mercer",
        email="alex@candidate.dev",
        availability=AvailabilityStatus.IMMEDIATE,
        preferred_employment_types=[EmploymentType.FULL_TIME, EmploymentType.REMOTE],
        skills=[skill],
        experiences=[exp],
        education=[edu],
    )
    assert profile.skill_names() == {"python"}
    assert profile.version == 1

    with pytest.raises(ValueError, match="end_date cannot precede start_date"):
        WorkExperience(
            company="BadCo",
            title="Dev",
            start_date=date(2022, 1, 1),
            end_date=date(2020, 1, 1),
        )

    with pytest.raises(ValueError, match="end_year cannot precede start_year"):
        EducationRecord(
            institution="Uni",
            degree="BS",
            start_year=2020,
            end_year=2018,
        )
