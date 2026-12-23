"""Configurable multi-stage ATS pipeline engine with transition guards and history."""

from __future__ import annotations

from smarthire_enterprise.core.exceptions import (
    ConflictError,
    NotFoundError,
    WorkflowTransitionError,
)
from smarthire_enterprise.models.ats import (
    HiringPipeline,
    JobApplication,
    StageConfig,
    StageHistoryEntry,
)
from smarthire_enterprise.models.base import utc_now
from smarthire_enterprise.models.enums import ApplicationStage


class ATSPipelineEngine:
    """Manages job applications, pipeline stages, duplicate guards, and transitions."""

    TERMINAL_STAGES: frozenset[ApplicationStage] = frozenset(
        {ApplicationStage.HIRED, ApplicationStage.REJECTED, ApplicationStage.WITHDRAWN}
    )

    def __init__(self) -> None:
        self._pipelines: dict[str, HiringPipeline] = {}
        self._applications: dict[str, JobApplication] = {}
        self._default_pipeline = self._build_default_pipeline()
        self._pipelines[self._default_pipeline.id] = self._default_pipeline

    @staticmethod
    def _build_default_pipeline() -> HiringPipeline:
        stages = [
            StageConfig(stage=ApplicationStage.APPLIED, display_name="Applied", order_index=0, sla_hours=48),
            StageConfig(stage=ApplicationStage.SCREENING, display_name="Screening", order_index=1, sla_hours=72),
            StageConfig(stage=ApplicationStage.PHONE_SCREEN, display_name="Phone Screen", order_index=2, sla_hours=96),
            StageConfig(stage=ApplicationStage.TECHNICAL_INTERVIEW, display_name="Technical Interview", order_index=3, sla_hours=120),
            StageConfig(stage=ApplicationStage.FINAL_REVIEW, display_name="Final Review", order_index=4, sla_hours=72),
            StageConfig(stage=ApplicationStage.OFFER_EXTENDED, display_name="Offer Extended", order_index=5, sla_hours=120),
            StageConfig(stage=ApplicationStage.HIRED, display_name="Hired", order_index=6, is_terminal=True),
            StageConfig(stage=ApplicationStage.REJECTED, display_name="Rejected", order_index=7, is_terminal=True),
            StageConfig(stage=ApplicationStage.WITHDRAWN, display_name="Withdrawn", order_index=8, is_terminal=True),
        ]
        return HiringPipeline(name="Default Enterprise Pipeline", is_default=True, stages=stages)

    def register_pipeline(self, pipeline: HiringPipeline) -> HiringPipeline:
        """Register a custom hiring pipeline."""
        self._pipelines[pipeline.id] = pipeline
        return pipeline

    def submit_application(
        self,
        *,
        job_id: str,
        candidate_id: str,
        match_score: float = 0.0,
        pipeline_id: str | None = None,
        resume_id: str | None = None,
        cover_letter: str = "",
        source: str = "direct",
        tenant_id: str = "default",
    ) -> JobApplication:
        """Create a new JobApplication while enforcing uniqueness per (job_id, candidate_id)."""
        for app in self._applications.values():
            if (
                app.job_id == job_id
                and app.candidate_id == candidate_id
                and not app.is_deleted
                and app.stage != ApplicationStage.WITHDRAWN
            ):
                raise ConflictError(f"Candidate {candidate_id} already has an active application for job {job_id}")

        pipe_id = pipeline_id or self._default_pipeline.id
        if pipe_id not in self._pipelines:
            raise NotFoundError(f"HiringPipeline {pipe_id} not found")

        now = utc_now()
        app = JobApplication(
            job_id=job_id,
            candidate_id=candidate_id,
            pipeline_id=pipe_id,
            resume_id=resume_id,
            stage=ApplicationStage.APPLIED,
            stage_entered_at=now,
            match_score=match_score,
            cover_letter=cover_letter,
            source=source,
            tenant_id=tenant_id,
            stage_history=[
                StageHistoryEntry(
                    from_stage=None,
                    to_stage=ApplicationStage.APPLIED,
                    actor_id=candidate_id,
                    reason="Application submitted",
                    entered_at=now,
                )
            ],
        )
        self._applications[app.id] = app
        return app

    def get_application(self, app_id: str) -> JobApplication:
        """Fetch an application by ID."""
        if app_id not in self._applications:
            raise NotFoundError(f"JobApplication {app_id} not found")
        return self._applications[app_id]

    def transition_stage(
        self,
        app_id: str,
        target_stage: ApplicationStage,
        actor_id: str,
        *,
        reason: str = "",
    ) -> JobApplication:
        """Move an application to a new stage, enforcing terminal state invariants."""
        app = self.get_application(app_id)
        if app.stage == target_stage:
            raise WorkflowTransitionError(f"Application {app_id} is already in {target_stage.value}")
        if app.stage in self.TERMINAL_STAGES:
            raise WorkflowTransitionError(
                f"Cannot transition from terminal stage {app.stage.value}"
            )

        now = utc_now()
        prev = app.stage
        app.stage = target_stage
        app.stage_entered_at = now
        if target_stage == ApplicationStage.REJECTED and reason:
            app.rejection_reason = reason
        app.stage_history.append(
            StageHistoryEntry(
                from_stage=prev,
                to_stage=target_stage,
                actor_id=actor_id,
                reason=reason,
                entered_at=now,
            )
        )
        app.bump_version()
        app.touch()
        return app

    def bulk_transition(
        self,
        app_ids: list[str],
        target_stage: ApplicationStage,
        actor_id: str,
        *,
        reason: str = "",
    ) -> tuple[list[str], dict[str, str]]:
        """Transition multiple applications, returning (succeeded_ids, failed_reasons)."""
        succeeded: list[str] = []
        failed: dict[str, str] = {}
        for aid in app_ids:
            try:
                self.transition_stage(aid, target_stage, actor_id, reason=reason)
                succeeded.append(aid)
            except Exception as exc:
                failed[aid] = str(exc)
        return succeeded, failed
