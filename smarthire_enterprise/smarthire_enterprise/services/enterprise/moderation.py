"""Automated spam/scam job posting detector and admin moderation queue."""

from __future__ import annotations

import re
from dataclasses import dataclass

from smarthire_enterprise.models.enums import JobStatus, ModerationStatus
from smarthire_enterprise.models.job import JobPosting


@dataclass(frozen=True, slots=True)
class ModerationAssessment:
    """Automated risk assessment for a job posting."""

    job_id: str
    recommended_status: ModerationStatus
    risk_score: int
    reasons: tuple[str, ...]


class ContentModerationService:
    """Scans job postings for scam/spam indicators and manages admin moderation actions."""

    SCAM_PATTERNS: tuple[tuple[re.Pattern[str], int, str], ...] = (
        (re.compile(r"\b(?:registration fee|upfront fee|training deposit|pay to apply)\b", re.I), 55, "Requests upfront payment from applicants"),
        (re.compile(r"\b(?:wire transfer|western union|crypto wallet|gift card)\b", re.I), 60, "References high-risk payment methods"),
        (re.compile(r"\b(?:guaranteed \$?\d+k?\s*(?:per|a)\s*(?:day|week)|get rich quick)\b", re.I), 45, "Unrealistic guaranteed income claim"),
        (re.compile(r"\b(?:whatsapp only|telegram me|dm on signal)\b", re.I), 30, "Attempts to move communication off-platform"),
    )

    def assess_job(self, job: JobPosting) -> ModerationAssessment:
        """Score a JobPosting for scam/spam risk in [0, 100]."""
        text = f"{job.title}\n{job.description}\n{job.requirements}".strip()
        risk = 0
        reasons: list[str] = []

        for pattern, points, reason in self.SCAM_PATTERNS:
            if pattern.search(text):
                risk += points
                reasons.append(reason)

        if text.count("!") >= 6:
            risk += 15
            reasons.append("Excessive exclamation marks")

        alpha = [c for c in job.title if c.isalpha()]
        if len(alpha) >= 8 and sum(1 for c in alpha if c.isupper()) / len(alpha) > 0.75:
            risk += 15
            reasons.append("Excessive all-caps in job title")

        risk = min(100, risk)
        if risk >= 50:
            status = ModerationStatus.FLAGGED
        elif risk >= 25:
            status = ModerationStatus.PENDING_REVIEW
        else:
            status = ModerationStatus.CLEAN

        return ModerationAssessment(
            job_id=job.id,
            recommended_status=status,
            risk_score=risk,
            reasons=tuple(reasons),
        )

    def apply_assessment(self, job: JobPosting) -> ModerationAssessment:
        """Assess a job and update its moderation_status (and status if FLAGGED)."""
        assessment = self.assess_job(job)
        job.moderation_status = assessment.recommended_status
        if assessment.recommended_status == ModerationStatus.FLAGGED:
            job.status = JobStatus.FLAGGED
        job.touch()
        return assessment

    @staticmethod
    def admin_approve(job: JobPosting) -> JobPosting:
        """Mark a reviewed job as CLEAN and restore PUBLISHED if it was FLAGGED."""
        job.moderation_status = ModerationStatus.CLEAN
        if job.status == JobStatus.FLAGGED:
            job.status = JobStatus.PUBLISHED
        job.bump_version()
        job.touch()
        return job

    @staticmethod
    def admin_reject(job: JobPosting) -> JobPosting:
        """Reject a flagged job and archive it."""
        job.moderation_status = ModerationStatus.REJECTED
        job.status = JobStatus.ARCHIVED
        job.bump_version()
        job.touch()
        return job
