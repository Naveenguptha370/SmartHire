"""Unit tests for CandidateDeduplicationService."""

from __future__ import annotations

from datetime import date

from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill, WorkExperience
from smarthire_enterprise.models.enums import ProficiencyLevel
from smarthire_enterprise.services.candidate.deduplication import CandidateDeduplicationService


def test_find_duplicates_across_email_phone_linkedin() -> None:
    svc = CandidateDeduplicationService()
    c1 = CandidateProfile(
        user_id="u1",
        full_name="Alex Mercer",
        email="alex.mercer+jobs@gmail.com",
        phone="+1 (555) 234-5678",
        linkedin_url="https://www.linkedin.com/in/alexmercer/",
        skills=[CandidateSkill(name="Python", proficiency=ProficiencyLevel.ADVANCED)],
    )
    c2 = CandidateProfile(
        user_id="u2",
        full_name="Alex Mercer",
        email="alexmercer@gmail.com",
        phone="555-234-5678",
        linkedin_url="http://linkedin.com/in/alexmercer",
        location="Seattle, WA",
        skills=[CandidateSkill(name="Docker", proficiency=ProficiencyLevel.EXPERT)],
        experiences=[
            WorkExperience(company="CloudScale", title="Backend Eng", start_date=date(2022, 1, 1), is_current=True)
        ],
    )
    c3 = CandidateProfile(
        user_id="u3",
        full_name="Priya Nair",
        email="priya@example.com",
        phone="555-999-0000",
    )

    matches = svc.find_duplicates([c1, c2, c3], threshold=0.65)
    assert len(matches) == 1
    assert matches[0].confidence == 1.0
    assert "email_match" in matches[0].signals
    assert "phone_match" in matches[0].signals

    merged = svc.merge_profiles(c1, c2)
    assert merged.location == "Seattle, WA"
    assert merged.version == 2
    assert merged.skill_names() == {"python", "docker"}
    assert len(merged.experiences) == 1
