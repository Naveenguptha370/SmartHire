"""Candidate profile, experience, education, certification, and referral models."""

from __future__ import annotations

from datetime import date

from pydantic import EmailStr, Field, model_validator

from smarthire_enterprise.models.base import (
    EntityBase,
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    VersionedMixin,
    generate_id,
)
from smarthire_enterprise.models.enums import (
    AvailabilityStatus,
    EmploymentType,
    ProficiencyLevel,
    SkillCategory,
)


class CandidateSkill(EntityBase):
    """Normalized skill entry with proficiency and years of experience."""

    id: str = Field(default_factory=lambda: generate_id("csk"))
    name: str = Field(min_length=1, max_length=80)
    canonical_name: str = ""
    category: SkillCategory = SkillCategory.TECHNICAL
    proficiency: ProficiencyLevel = ProficiencyLevel.INTERMEDIATE
    years_used: float = Field(default=1.0, ge=0.0, le=50.0)
    verified: bool = False

    def model_post_init(self, __context) -> None:
        if not self.canonical_name:
            self.canonical_name = self.name.strip().lower()


class WorkExperience(EntityBase):
    """Structured employment history item."""

    id: str = Field(default_factory=lambda: generate_id("exp"))
    company: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=120)
    location: str = ""
    start_date: date
    end_date: date | None = None
    is_current: bool = False
    description: str = ""
    achievements: list[str] = Field(default_factory=list)
    skills_used: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dates(self) -> WorkExperience:
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("WorkExperience end_date cannot precede start_date")
        if self.is_current and self.end_date is not None:
            raise ValueError("Current position cannot have an end_date")
        return self


class EducationRecord(EntityBase):
    """Structured academic degree or bootcamp record."""

    id: str = Field(default_factory=lambda: generate_id("edu"))
    institution: str = Field(min_length=1, max_length=150)
    degree: str = Field(min_length=1, max_length=100)
    field_of_study: str = ""
    start_year: int = Field(ge=1950, le=2100)
    end_year: int | None = Field(default=None, ge=1950, le=2100)
    gpa: float | None = Field(default=None, ge=0.0, le=4.5)

    @model_validator(mode="after")
    def validate_years(self) -> EducationRecord:
        if self.end_year is not None and self.end_year < self.start_year:
            raise ValueError("EducationRecord end_year cannot precede start_year")
        return self


class Certification(EntityBase):
    """Professional certification or license."""

    id: str = Field(default_factory=lambda: generate_id("crt"))
    name: str = Field(min_length=1, max_length=150)
    issuer: str = Field(min_length=1, max_length=120)
    issued_date: date
    expiry_date: date | None = None
    credential_id: str = ""
    credential_url: str = ""


class PortfolioProject(EntityBase):
    """Candidate project or open-source contribution."""

    id: str = Field(default_factory=lambda: generate_id("prj"))
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    url: str = ""
    technologies: list[str] = Field(default_factory=list)


class CandidateProfile(EntityBase, TimestampMixin, SoftDeleteMixin, VersionedMixin, TenantScopedMixin):
    """Comprehensive enterprise candidate profile."""

    id: str = Field(default_factory=lambda: generate_id("cnd"))
    user_id: str
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    headline: str = ""
    bio: str = ""
    phone: str = ""
    location: str = ""
    willing_to_relocate: bool = False
    open_to_remote: bool = True
    experience_years: float = Field(default=0.0, ge=0.0, le=60.0)
    expected_salary: int | None = Field(default=None, ge=0)
    salary_currency: str = "USD"
    availability: AvailabilityStatus = AvailabilityStatus.ONE_MONTH
    preferred_employment_types: list[EmploymentType] = Field(
        default_factory=lambda: [EmploymentType.FULL_TIME]
    )
    linkedin_url: str = ""
    github_url: str = ""
    portfolio_url: str = ""
    skills: list[CandidateSkill] = Field(default_factory=list)
    experiences: list[WorkExperience] = Field(default_factory=list)
    education: list[EducationRecord] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)
    projects: list[PortfolioProject] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    source: str = "direct"

    def skill_names(self) -> set[str]:
        """Return lowercase set of candidate skill canonical names."""
        return {s.canonical_name for s in self.skills}


class CandidateNote(EntityBase, TimestampMixin, TenantScopedMixin):
    """Internal recruiter/interviewer note attached to a candidate."""

    id: str = Field(default_factory=lambda: generate_id("not"))
    candidate_id: str
    author_id: str
    content: str = Field(min_length=1, max_length=4000)
    is_private: bool = False


class CandidateReferral(EntityBase, TimestampMixin, TenantScopedMixin):
    """Employee referral record for a candidate."""

    id: str = Field(default_factory=lambda: generate_id("ref"))
    candidate_id: str
    referrer_user_id: str
    job_id: str | None = None
    relationship: str = "colleague"
    endorsement_note: str = ""
    bonus_eligible: bool = True
