"""Unit tests for ContentModerationService."""

from __future__ import annotations

from smarthire_enterprise.models.enums import JobStatus, ModerationStatus
from smarthire_enterprise.models.job import JobPosting
from smarthire_enterprise.services.enterprise.moderation import ContentModerationService


def test_spam_scam_job_detection_and_admin_actions() -> None:
    svc = ContentModerationService()
    scam_job = JobPosting(
        company_id="c1",
        recruiter_id="r1",
        title="WORK FROM HOME NOW",
        description="Guaranteed $5000 per week! Pay a small registration fee via wire transfer to start!",
        location="Remote",
        status=JobStatus.PUBLISHED,
    )
    res = svc.apply_assessment(scam_job)
    assert res.risk_score >= 50
    assert scam_job.moderation_status == ModerationStatus.FLAGGED
    assert scam_job.status == JobStatus.FLAGGED

    svc.admin_reject(scam_job)
    assert scam_job.moderation_status == ModerationStatus.REJECTED
    assert scam_job.status == JobStatus.ARCHIVED

    clean_job = JobPosting(
        company_id="c1",
        recruiter_id="r1",
        title="Senior Python Engineer",
        description="Join our backend team to build scalable APIs and data pipelines.",
        location="Austin, TX",
        status=JobStatus.PUBLISHED,
    )
    clean_res = svc.apply_assessment(clean_job)
    assert clean_res.recommended_status == ModerationStatus.CLEAN
    assert clean_res.risk_score == 0
