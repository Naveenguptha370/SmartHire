"""Applicant Tracking System (ATS) models: applications, pipelines, screening, and offers."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field

from smarthire_enterprise.models.base import (
    EntityBase,
    SoftDeleteMixin,
    TenantScopedMixin,
    TimestampMixin,
    VersionedMixin,
    generate_id,
    utc_now,
)
from smarthire_enterprise.models.enums import ApplicationStage, OfferStatus


class StageConfig(EntityBase):
    """Configuration for a single stage inside a HiringPipeline."""

    stage: ApplicationStage
    display_name: str
    order_index: int = Field(ge=0)
    sla_hours: int = Field(default=72, ge=1, le=720)
    is_terminal: bool = False


class HiringPipeline(EntityBase, TimestampMixin, TenantScopedMixin):
    """Configurable multi-stage hiring pipeline template."""

    id: str = Field(default_factory=lambda: generate_id("pip"))
    name: str = Field(min_length=2, max_length=120)
    is_default: bool = False
    stages: list[StageConfig] = Field(default_factory=list)


class StageHistoryEntry(EntityBase):
    """Audit trail entry for an application's stage transitions."""

    from_stage: ApplicationStage | None = None
    to_stage: ApplicationStage
    actor_id: str
    reason: str = ""
    entered_at: datetime = Field(default_factory=utc_now)


class ScreeningQuestion(EntityBase):
    """Pre-application screening or knockout question."""

    id: str = Field(default_factory=lambda: generate_id("sqn"))
    prompt: str = Field(min_length=5, max_length=500)
    question_type: str = "boolean"  # boolean | choice | numeric | text
    is_knockout: bool = False
    expected_answer: str = ""
    weight: float = Field(default=1.0, ge=0.0, le=10.0)


class ScreeningAnswer(EntityBase):
    """Candidate's response to a ScreeningQuestion."""

    question_id: str
    answer_value: str


class JobApplication(EntityBase, TimestampMixin, SoftDeleteMixin, VersionedMixin, TenantScopedMixin):
    """Core ATS application entity linking a candidate to a job posting."""

    id: str = Field(default_factory=lambda: generate_id("app"))
    job_id: str
    candidate_id: str
    pipeline_id: str | None = None
    resume_id: str | None = None
    stage: ApplicationStage = ApplicationStage.APPLIED
    stage_entered_at: datetime = Field(default_factory=utc_now)
    match_score: float = Field(default=0.0, ge=0.0, le=100.0)
    screening_score: float = Field(default=0.0, ge=0.0, le=100.0)
    knockout_failed: bool = False
    source: str = "direct"
    cover_letter: str = ""
    rejection_reason: str = ""
    tags: list[str] = Field(default_factory=list)
    stage_history: list[StageHistoryEntry] = Field(default_factory=list)


class EmploymentOffer(EntityBase, TimestampMixin, VersionedMixin, TenantScopedMixin):
    """Formal employment offer with compensation breakdown and approval tracking."""

    id: str = Field(default_factory=lambda: generate_id("ofr"))
    application_id: str
    job_id: str
    candidate_id: str
    base_salary: int = Field(gt=0)
    bonus_target_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    equity_shares: int = Field(default=0, ge=0)
    sign_on_bonus: int = Field(default=0, ge=0)
    currency: str = "USD"
    start_date_iso: str
    expires_at: datetime
    status: OfferStatus = OfferStatus.DRAFT
    approver_ids: list[str] = Field(default_factory=list)
    approved_by: list[str] = Field(default_factory=list)
    signed_by_candidate_at: datetime | None = None
