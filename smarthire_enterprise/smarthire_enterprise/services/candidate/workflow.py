"""Candidate profile completeness scoring and recruitment lifecycle state machine."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from smarthire_enterprise.core.exceptions import WorkflowTransitionError
from smarthire_enterprise.models.candidate import CandidateProfile


class CandidateLifecycleState(str, Enum):
    """Macro recruitment states for a candidate in the enterprise CRM."""

    PROSPECT = "PROSPECT"
    ACTIVE = "ACTIVE"
    IN_PROCESS = "IN_PROCESS"
    OFFER_PENDING = "OFFER_PENDING"
    PLACED = "PLACED"
    ARCHIVED = "ARCHIVED"
    DO_NOT_CONTACT = "DO_NOT_CONTACT"


_ALLOWED_TRANSITIONS: dict[CandidateLifecycleState, set[CandidateLifecycleState]] = {
    CandidateLifecycleState.PROSPECT: {
        CandidateLifecycleState.ACTIVE,
        CandidateLifecycleState.ARCHIVED,
        CandidateLifecycleState.DO_NOT_CONTACT,
    },
    CandidateLifecycleState.ACTIVE: {
        CandidateLifecycleState.IN_PROCESS,
        CandidateLifecycleState.ARCHIVED,
        CandidateLifecycleState.DO_NOT_CONTACT,
    },
    CandidateLifecycleState.IN_PROCESS: {
        CandidateLifecycleState.OFFER_PENDING,
        CandidateLifecycleState.ACTIVE,
        CandidateLifecycleState.ARCHIVED,
        CandidateLifecycleState.DO_NOT_CONTACT,
    },
    CandidateLifecycleState.OFFER_PENDING: {
        CandidateLifecycleState.PLACED,
        CandidateLifecycleState.ACTIVE,
        CandidateLifecycleState.ARCHIVED,
    },
    CandidateLifecycleState.PLACED: {
        CandidateLifecycleState.ACTIVE,
        CandidateLifecycleState.ARCHIVED,
    },
    CandidateLifecycleState.ARCHIVED: {
        CandidateLifecycleState.ACTIVE,
        CandidateLifecycleState.DO_NOT_CONTACT,
    },
    CandidateLifecycleState.DO_NOT_CONTACT: {
        CandidateLifecycleState.ARCHIVED,
    },
}


@dataclass(frozen=True, slots=True)
class ProfileCompletenessReport:
    """Breakdown of candidate profile completeness (0-100)."""

    score: int
    completed_sections: tuple[str, ...]
    missing_sections: tuple[str, ...]
    recommendations: tuple[str, ...]
    is_submission_ready: bool


@dataclass(frozen=True, slots=True)
class StateTransitionEvent:
    """Immutable audit record of a candidate lifecycle transition."""

    candidate_id: str
    from_state: CandidateLifecycleState
    to_state: CandidateLifecycleState
    actor_id: str
    reason: str = ""
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class CandidateWorkflowService:
    """Evaluates candidate readiness and enforces lifecycle state transitions."""

    def __init__(self) -> None:
        self._states: dict[str, CandidateLifecycleState] = {}
        self._history: dict[str, list[StateTransitionEvent]] = {}

    def compute_completeness(
        self,
        profile: CandidateProfile,
        *,
        min_submission_score: int = 60,
    ) -> ProfileCompletenessReport:
        """Calculate weighted profile completeness score out of 100."""
        checks: list[tuple[str, int, bool, str]] = [
            ("contact_info", 15, bool(profile.full_name and profile.email and profile.location), "Add your city/location."),
            ("headline_bio", 15, bool(profile.headline and len(profile.bio) >= 30), "Write a headline and short bio (30+ chars)."),
            ("skills", 25, len(profile.skills) >= 3, "Add at least 3 core skills."),
            ("work_experience", 25, len(profile.experiences) >= 1, "Add at least 1 work experience entry."),
            ("education", 10, len(profile.education) >= 1, "Add your education history."),
            ("professional_links", 5, bool(profile.linkedin_url or profile.github_url or profile.portfolio_url), "Link LinkedIn, GitHub, or portfolio."),
            ("compensation_preferences", 5, profile.expected_salary is not None, "Set expected salary for better job matches."),
        ]

        score = 0
        completed: list[str] = []
        missing: list[str] = []
        recommendations: list[str] = []
        for section, weight, passed, tip in checks:
            if passed:
                score += weight
                completed.append(section)
            else:
                missing.append(section)
                recommendations.append(tip)

        return ProfileCompletenessReport(
            score=score,
            completed_sections=tuple(completed),
            missing_sections=tuple(missing),
            recommendations=tuple(recommendations),
            is_submission_ready=score >= min_submission_score,
        )

    def get_state(self, candidate_id: str) -> CandidateLifecycleState:
        """Return current lifecycle state for a candidate, defaulting to PROSPECT."""
        return self._states.get(candidate_id, CandidateLifecycleState.PROSPECT)

    def transition_state(
        self,
        candidate_id: str,
        target_state: CandidateLifecycleState,
        actor_id: str,
        *,
        reason: str = "",
    ) -> StateTransitionEvent:
        """Transition a candidate to a new lifecycle state if allowed."""
        current = self.get_state(candidate_id)
        if current == target_state:
            raise WorkflowTransitionError(
                f"Candidate {candidate_id} is already in state {target_state.value}"
            )
        allowed = _ALLOWED_TRANSITIONS.get(current, set())
        if target_state not in allowed:
            raise WorkflowTransitionError(
                f"Cannot transition candidate from {current.value} to {target_state.value}"
            )
        self._states[candidate_id] = target_state
        event = StateTransitionEvent(
            candidate_id=candidate_id,
            from_state=current,
            to_state=target_state,
            actor_id=actor_id,
            reason=reason,
        )
        self._history.setdefault(candidate_id, []).append(event)
        return event

    def get_history(self, candidate_id: str) -> list[StateTransitionEvent]:
        """Return chronological list of lifecycle transitions for a candidate."""
        return list(self._history.get(candidate_id, []))
