"""Unit tests for JobTemplateService."""

from __future__ import annotations

from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.services.jobs.templates import JobTemplate, JobTemplateService


def test_job_template_instantiation_and_cloning() -> None:
    svc = JobTemplateService()
    tpl = svc.register_template(
        JobTemplate(
            name="Backend Python",
            department="Engineering",
            title_template="{level} Python Engineer ({team})",
            description_template="Join {company} on the {team} team to build scalable APIs.",
            default_skills=("Python", "FastAPI", "PostgreSQL"),
            default_salary_min=130000,
            default_salary_max=170000,
        )
    )
    assert len(svc.list_templates("Engineering")) == 1

    job = svc.instantiate_job(
        tpl.id,
        company_id="cmp_1",
        recruiter_id="rec_1",
        location="Remote",
        is_remote=True,
        variables={"level": "Senior", "team": "Core Platform", "company": "TechNova"},
    )
    assert job.title == "Senior Python Engineer (Core Platform)"
    assert "TechNova" in job.description
    assert job.status == JobStatus.DRAFT
    assert len(job.skills) == 3

    job.views_count = 42
    cloned = svc.clone_job(job, new_recruiter_id="rec_2")
    assert cloned.id != job.id
    assert cloned.views_count == 0
    assert cloned.recruiter_id == "rec_2"
