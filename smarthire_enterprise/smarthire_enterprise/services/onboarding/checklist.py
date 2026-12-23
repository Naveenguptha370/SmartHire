"""New-hire onboarding checklist generator and Day-1 readiness tracker."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.models.base import generate_id


@dataclass
class OnboardingTask:
    """Single actionable onboarding task."""

    title: str
    owner_team: str  # IT | HR | MANAGER | NEW_HIRE
    is_required_for_day_one: bool = True
    completed: bool = False
    completed_at: datetime | None = None
    id: str = field(default_factory=lambda: generate_id("tsk"))


@dataclass
class OnboardingPlan:
    """Structured onboarding plan for a new hire."""

    candidate_id: str
    department: str
    start_date_iso: str
    tasks: list[OnboardingTask] = field(default_factory=list)
    id: str = field(default_factory=lambda: generate_id("obp"))

    @property
    def completion_pct(self) -> float:
        if not self.tasks:
            return 100.0
        done = sum(1 for t in self.tasks if t.completed)
        return round((done / len(self.tasks)) * 100.0, 2)

    @property
    def day_one_ready(self) -> bool:
        return all(t.completed for t in self.tasks if t.is_required_for_day_one)


class OnboardingChecklistService:
    """Generates department-specific onboarding checklists and tracks readiness."""

    def __init__(self) -> None:
        self._plans: dict[str, OnboardingPlan] = {}

    def create_plan(
        self,
        *,
        candidate_id: str,
        department: str,
        start_date_iso: str,
    ) -> OnboardingPlan:
        """Build a standard + department-specific onboarding task checklist."""
        tasks = [
            OnboardingTask("Verify I-9 / work authorization documents", "HR", True),
            OnboardingTask("Provision corporate email & SSO account", "IT", True),
            OnboardingTask("Ship laptop & security hardware key", "IT", True),
            OnboardingTask("Complete security & privacy compliance training", "NEW_HIRE", False),
            OnboardingTask("Schedule 30/60/90-day onboarding sync", "MANAGER", False),
        ]
        if department.strip().lower() in {"engineering", "data & ai", "platform"}:
            tasks.append(OnboardingTask("Grant GitHub & staging environment access", "IT", True))
        plan = OnboardingPlan(
            candidate_id=candidate_id,
            department=department,
            start_date_iso=start_date_iso,
            tasks=tasks,
        )
        self._plans[plan.id] = plan
        return plan

    def complete_task(self, plan_id: str, task_id: str) -> OnboardingPlan:
        """Mark an onboarding task as completed."""
        if plan_id not in self._plans:
            raise NotFoundError(f"OnboardingPlan {plan_id} not found")
        plan = self._plans[plan_id]
        for task in plan.tasks:
            if task.id == task_id:
                task.completed = True
                task.completed_at = datetime.now(timezone.utc)
                return plan
        raise NotFoundError(f"OnboardingTask {task_id} not found")
