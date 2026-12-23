"""Company, hiring team, job requisition, and job posting domain models."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field, model_validator

from smarthire_enterprise.models.base import (
    EntityBase,
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    VersionedMixin,
    generate_id,
)
from smarthire_enterprise.models.enums import EmploymentType, JobStatus, ModerationStatus


class CompanyProfile(EntityBase, TimestampMixin, SoftDeleteMixin, TenantScopedMixin):
    """Employer company profile and branding metadata."""

    id: str = Field(default_factory=lambda: generate_id("cmp"))
    name: str = Field(min_length=2, max_length=150)
    slug: str = Field(min_length=2, max_length=160)
    industry: str = Field(min_length=2, max_length=100)
    size_band: str = "51-200"
    website: str = ""
    headquarters: str = ""
    description: str = ""
    culture_highlights: list[str] = Field(default_factory=list)
    benefits: list[str] = Field(default_factory=list)
    verified: bool = False


class HiringTeamMember(EntityBase):
    """Recruiter, hiring manager, or interviewer assigned to a job."""

    id: str = Field(default_factory=lambda: generate_id("htm"))
    user_id: str
    role: str = "RECRUITER"
    is_lead: bool = False


class JobSkillRequirement(EntityBase):
    """Weighted skill requirement attached to a job posting."""

    id: str = Field(default_factory=lambda: generate_id("jsk"))
    skill_name: str = Field(min_length=1, max_length=80)
    is_required: bool = True
    min_years: float = Field(default=0.0, ge=0.0, le=30.0)
    weight: float = Field(default=1.0, ge=0.1, le=5.0)


class JobRequisition(EntityBase, TimestampMixin, VersionedMixin, TenantScopedMixin):
    """Internal headcount requisition requiring approval prior to publishing."""

    id: str = Field(default_factory=lambda: generate_id("req"))
    company_id: str
    department: str = Field(min_length=2, max_length=100)
    title: str = Field(min_length=3, max_length=150)
    headcount: int = Field(default=1, ge=1, le=500)
    filled_count: int = Field(default=0, ge=0)
    budget_min: int | None = Field(default=None, ge=0)
    budget_max: int | None = Field(default=None, ge=0)
    currency: str = "USD"
    hiring_manager_id: str
    approver_ids: list[str] = Field(default_factory=list)
    approved_by: list[str] = Field(default_factory=list)
    status: JobStatus = JobStatus.DRAFT
    justification: str = ""

    @model_validator(mode="after")
    def validate_budget(self) -> JobRequisition:
        if self.budget_min is not None and self.budget_max is not None and self.budget_max < self.budget_min:
            raise ValueError("budget_max cannot be less than budget_min")
        return self

    @property
    def remaining_headcount(self) -> int:
        return max(0, self.headcount - self.filled_count)


class JobPosting(EntityBase, TimestampMixin, SoftDeleteMixin, VersionedMixin, TenantScopedMixin):
    """Public or internal job posting with compensation, skills, and lifecycle metadata."""

    id: str = Field(default_factory=lambda: generate_id("job"))
    requisition_id: str | None = None
    company_id: str
    recruiter_id: str
    department: str = "Engineering"
    title: str = Field(min_length=3, max_length=160)
    slug: str = ""
    description: str = Field(min_length=20)
    requirements: str = ""
    responsibilities: str = ""
    location: str = Field(min_length=2, max_length=120)
    is_remote: bool = False
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    currency: str = "USD"
    experience_min: float = Field(default=0.0, ge=0.0, le=40.0)
    experience_max: float | None = Field(default=None, ge=0.0, le=50.0)
    status: JobStatus = JobStatus.DRAFT
    moderation_status: ModerationStatus = ModerationStatus.CLEAN
    skills: list[JobSkillRequirement] = Field(default_factory=list)
    hiring_team: list[HiringTeamMember] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    views_count: int = Field(default=0, ge=0)
    applications_count: int = Field(default=0, ge=0)
    published_at: datetime | None = None
    expires_at: datetime | None = None

    @model_validator(mode="after")
    def validate_ranges(self) -> JobPosting:
        if self.salary_min is not None and self.salary_max is not None and self.salary_max < self.salary_min:
            raise ValueError("salary_max cannot be less than salary_min")
        if self.experience_max is not None and self.experience_max < self.experience_min:
            raise ValueError("experience_max cannot be less than experience_min")
        return self


class JobViewEvent(EntityBase, TenantScopedMixin):
    """Tracks job view impressions for conversion analytics."""

    id: str = Field(default_factory=lambda: generate_id("jvw"))
    job_id: str
    viewer_id: str | None = None
    source: str = "direct"
    viewed_at: datetime = Field(default_factory=lambda: datetime.now())
