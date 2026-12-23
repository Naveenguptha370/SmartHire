"""Unit tests for job, company, and requisition domain models."""

from __future__ import annotations

import pytest

from smarthire_enterprise.models.enums import EmploymentType, JobStatus
from smarthire_enterprise.models.job import (
    CompanyProfile,
    JobPosting,
    JobRequisition,
    JobSkillRequirement,
)


def test_company_requisition_and_job_posting_models() -> None:
    company = CompanyProfile(
        name="TechNova",
        slug="technova",
        industry="Cloud Software",
        headquarters="Austin, TX",
        verified=True,
    )
    assert company.id.startswith("cmp_")

    req = JobRequisition(
        company_id=company.id,
        department="Platform Engineering",
        title="Staff Python Engineer",
        headcount=3,
        filled_count=1,
        budget_min=150000,
        budget_max=190000,
        hiring_manager_id="usr_hm1",
    )
    assert req.remaining_headcount == 2

    job = JobPosting(
        requisition_id=req.id,
        company_id=company.id,
        recruiter_id="usr_rec1",
        title="Staff Python Engineer",
        description="Lead the architecture and scaling of our Python recruitment intelligence platform.",
        location="Austin, TX",
        is_remote=True,
        employment_type=EmploymentType.FULL_TIME,
        salary_min=150000,
        salary_max=190000,
        status=JobStatus.PUBLISHED,
        skills=[JobSkillRequirement(skill_name="Python", is_required=True, min_years=5.0)],
    )
    assert job.id.startswith("job_")
    assert len(job.skills) == 1

    with pytest.raises(ValueError, match="salary_max cannot be less than salary_min"):
        JobPosting(
            company_id=company.id,
            recruiter_id="usr_rec1",
            title="Bad Salary Job",
            description="A job posting with inverted salary bounds for validation testing.",
            location="Remote",
            salary_min=200000,
            salary_max=100000,
        )
