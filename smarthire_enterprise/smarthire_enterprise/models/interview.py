"""Interview scheduling, availability slots, rubrics, and scorecard domain models."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field, model_validator

from smarthire_enterprise.models.base import (
    EntityBase,
    TenantScopedMixin,
    TimestampMixin,
    VersionedMixin,
    generate_id,
)
from smarthire_enterprise.models.enums import InterviewMode, InterviewStatus


class AvailabilitySlot(EntityBase):
    """Timezone-aware availability window for a candidate or interviewer."""

    id: str = Field(default_factory=lambda: generate_id("slt"))
    owner_id: str
    start_utc: datetime
    end_utc: datetime
    timezone_name: str = "UTC"

    @model_validator(mode="after")
    def validate_window(self) -> AvailabilitySlot:
        if self.end_utc <= self.start_utc:
            raise ValueError("AvailabilitySlot end_utc must be after start_utc")
        return self


class InterviewerProfile(EntityBase, TimestampMixin, TenantScopedMixin):
    """Interviewer capabilities, weekly capacity, and calibration metadata."""

    id: str = Field(default_factory=lambda: generate_id("ivr"))
    user_id: str
    department: str = "Engineering"
    competencies: list[str] = Field(default_factory=list)
    max_interviews_per_week: int = Field(default=6, ge=1, le=30)
    is_shadow_eligible: bool = True
    is_calibrated: bool = True
    timezone_name: str = "UTC"


class InterviewSession(EntityBase, TimestampMixin, VersionedMixin, TenantScopedMixin):
    """Scheduled interview session with panel members and logistics."""

    id: str = Field(default_factory=lambda: generate_id("int"))
    application_id: str
    job_id: str
    candidate_id: str
    interviewer_ids: list[str] = Field(min_length=1)
    shadow_interviewer_id: str | None = None
    mode: InterviewMode = InterviewMode.VIDEO
    status: InterviewStatus = InterviewStatus.SCHEDULED
    title: str = "Technical Interview"
    scheduled_start_utc: datetime
    scheduled_end_utc: datetime
    meeting_link: str = ""
    location: str = ""
    rubric_id: str | None = None
    sequence_number: int = Field(default=1, ge=1)
    notes: str = ""

    @model_validator(mode="after")
    def validate_times(self) -> InterviewSession:
        if self.scheduled_end_utc <= self.scheduled_start_utc:
            raise ValueError("scheduled_end_utc must be after scheduled_start_utc")
        return self

    @property
    def duration_minutes(self) -> int:
        return int((self.scheduled_end_utc - self.scheduled_start_utc).total_seconds() // 60)


class RubricCriterion(EntityBase):
    """Single weighted evaluation dimension in an interview rubric."""

    id: str = Field(default_factory=lambda: generate_id("rcr"))
    name: str = Field(min_length=2, max_length=100)
    description: str = ""
    weight: float = Field(default=1.0, ge=0.1, le=10.0)
    max_score: int = Field(default=5, ge=3, le=10)
    is_knockout: bool = False
    min_passing_score: int = Field(default=2, ge=1)


class InterviewRubric(EntityBase, TimestampMixin, TenantScopedMixin):
    """Structured competency rubric with question bank."""

    id: str = Field(default_factory=lambda: generate_id("rub"))
    name: str = Field(min_length=2, max_length=120)
    role_family: str = "Engineering"
    criteria: list[RubricCriterion] = Field(default_factory=list)
    sample_questions: list[str] = Field(default_factory=list)


class CriterionScore(EntityBase):
    """Interviewer score and evidence for a single rubric criterion."""

    criterion_id: str
    criterion_name: str
    score: int = Field(ge=1, le=10)
    evidence: str = ""


class InterviewScorecard(EntityBase, TimestampMixin, TenantScopedMixin):
    """Submitted evaluation scorecard from a single interviewer."""

    id: str = Field(default_factory=lambda: generate_id("scd"))
    interview_id: str
    application_id: str
    interviewer_id: str
    rubric_id: str
    scores: list[CriterionScore] = Field(default_factory=list)
    recommendation: str = Field(default="HIRE", pattern="^(STRONG_HIRE|HIRE|NO_HIRE|STRONG_NO_HIRE)$")
    strengths: str = ""
    concerns: str = ""
    submitted: bool = False
    submitted_at: datetime | None = None
