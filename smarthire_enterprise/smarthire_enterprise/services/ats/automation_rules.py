"""Event-driven ATS automation rules for auto-advancement, knockout rejection, and tagging."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.ats.pipeline_engine import ATSPipelineEngine


@dataclass
class AutomationRule:
    """Declarative rule evaluated against applications in a trigger stage."""

    name: str
    trigger_stage: ApplicationStage
    target_stage: ApplicationStage | None = None
    min_match_score: float | None = None
    max_match_score: float | None = None
    on_knockout_failed: bool | None = None
    add_tags: tuple[str, ...] = ()
    reason: str = "Automated ATS rule"
    enabled: bool = True
    id: str = field(default_factory=lambda: generate_id("rul"))


@dataclass(frozen=True, slots=True)
class AutomationExecutionRecord:
    """Audit record of an automation rule firing on an application."""

    rule_id: str
    rule_name: str
    application_id: str
    action_taken: str
    executed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class ATSAutomationEngine:
    """Evaluates and executes declarative ATS workflow rules."""

    def __init__(self, pipeline: ATSPipelineEngine) -> None:
        self._pipeline = pipeline
        self._rules: list[AutomationRule] = []
        self._executions: list[AutomationExecutionRecord] = []

    def add_rule(self, rule: AutomationRule) -> AutomationRule:
        """Register an automation rule."""
        self._rules.append(rule)
        return rule

    @staticmethod
    def _matches(rule: AutomationRule, app: JobApplication) -> bool:
        if not rule.enabled or app.stage != rule.trigger_stage:
            return False
        if rule.min_match_score is not None and app.match_score < rule.min_match_score:
            return False
        if rule.max_match_score is not None and app.match_score > rule.max_match_score:
            return False
        if rule.on_knockout_failed is not None and app.knockout_failed != rule.on_knockout_failed:
            return False
        return True

    def evaluate(self, app: JobApplication) -> list[AutomationExecutionRecord]:
        """Evaluate all rules against a single application and execute matching actions."""
        fired: list[AutomationExecutionRecord] = []
        for rule in self._rules:
            if not self._matches(rule, app):
                continue
            actions: list[str] = []
            for tag in rule.add_tags:
                if tag not in app.tags:
                    app.tags.append(tag)
                    actions.append(f"tag:{tag}")
            if rule.target_stage and rule.target_stage != app.stage:
                self._pipeline.transition_stage(
                    app.id,
                    rule.target_stage,
                    actor_id=f"automation:{rule.id}",
                    reason=rule.reason,
                )
                actions.append(f"stage->{rule.target_stage.value}")
            rec = AutomationExecutionRecord(
                rule_id=rule.id,
                rule_name=rule.name,
                application_id=app.id,
                action_taken=",".join(actions) or "noop",
            )
            self._executions.append(rec)
            fired.append(rec)
        return fired

    def get_executions(self) -> list[AutomationExecutionRecord]:
        """Return all automation execution records."""
        return list(self._executions)
