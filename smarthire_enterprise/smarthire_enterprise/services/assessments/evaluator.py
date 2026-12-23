"""Timed candidate assessment session runner, auto-grader, and proctoring telemetry."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from smarthire_enterprise.core.exceptions import NotFoundError, WorkflowTransitionError
from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.services.assessments.question_bank import AssessmentQuestion


@dataclass
class AssessmentSession:
    """Tracks a candidate's active or completed assessment attempt."""

    candidate_id: str
    job_id: str
    questions: list[AssessmentQuestion]
    time_limit_minutes: int = 45
    id: str = field(default_factory=lambda: generate_id("asmt"))
    started_at: datetime | None = None
    submitted_at: datetime | None = None
    answers: dict[str, str] = field(default_factory=dict)
    tab_switch_count: int = 0
    status: str = "PENDING"  # PENDING | IN_PROGRESS | SUBMITTED | EXPIRED


@dataclass(frozen=True, slots=True)
class AssessmentResult:
    """Graded assessment outcome with integrity score."""

    session_id: str
    candidate_id: str
    earned_points: float
    max_points: float
    percentage: float
    passed: bool
    integrity_flag: bool
    domain_breakdown: dict[str, float]


class AssessmentEvaluatorService:
    """Manages timed assessment sessions and grades MCQ + keyword-rubric responses."""

    def __init__(self) -> None:
        self._sessions: dict[str, AssessmentSession] = {}

    def create_session(
        self,
        *,
        candidate_id: str,
        job_id: str,
        questions: list[AssessmentQuestion],
        time_limit_minutes: int = 45,
    ) -> AssessmentSession:
        sess = AssessmentSession(
            candidate_id=candidate_id,
            job_id=job_id,
            questions=questions,
            time_limit_minutes=time_limit_minutes,
        )
        self._sessions[sess.id] = sess
        return sess

    def get_session(self, session_id: str) -> AssessmentSession:
        if session_id not in self._sessions:
            raise NotFoundError(f"AssessmentSession {session_id} not found")
        return self._sessions[session_id]

    def start_session(self, session_id: str, *, now: datetime | None = None) -> AssessmentSession:
        sess = self.get_session(session_id)
        if sess.status != "PENDING":
            raise WorkflowTransitionError("Assessment session has already started")
        sess.started_at = now or datetime.now(timezone.utc)
        sess.status = "IN_PROGRESS"
        return sess

    def record_tab_switch(self, session_id: str) -> int:
        sess = self.get_session(session_id)
        sess.tab_switch_count += 1
        return sess.tab_switch_count

    def submit_and_grade(
        self,
        session_id: str,
        answers: dict[str, str],
        *,
        pass_threshold_pct: float = 65.0,
        max_tab_switches: int = 3,
        now: datetime | None = None,
    ) -> AssessmentResult:
        """Grade submitted answers, check time limit, and compute domain breakdown."""
        sess = self.get_session(session_id)
        if sess.status != "IN_PROGRESS" or sess.started_at is None:
            raise WorkflowTransitionError("Session must be IN_PROGRESS to submit")

        ts = now or datetime.now(timezone.utc)
        if ts > sess.started_at + timedelta(minutes=sess.time_limit_minutes):
            sess.status = "EXPIRED"
            raise WorkflowTransitionError("Assessment time limit exceeded")

        sess.answers = dict(answers)
        sess.submitted_at = ts
        sess.status = "SUBMITTED"

        earned = 0.0
        total = 0.0
        domain_earned: dict[str, float] = {}
        domain_total: dict[str, float] = {}

        for q in sess.questions:
            total += q.points
            domain_total[q.domain] = domain_total.get(q.domain, 0.0) + q.points
            ans = (answers.get(q.id) or "").strip()
            pts = 0.0
            if q.question_type == "mcq":
                if ans.lower() == q.correct_option.strip().lower():
                    pts = float(q.points)
            elif q.question_type == "keyword_rubric" and q.rubric_keywords:
                ans_low = ans.lower()
                hits = sum(1 for kw in q.rubric_keywords if kw.lower() in ans_low)
                pts = round(q.points * (hits / len(q.rubric_keywords)), 2)

            earned += pts
            domain_earned[q.domain] = domain_earned.get(q.domain, 0.0) + pts

        pct = round((earned / total) * 100.0, 2) if total > 0 else 0.0
        breakdown = {
            dom: round((domain_earned.get(dom, 0.0) / dom_tot) * 100.0, 2)
            for dom, dom_tot in domain_total.items()
            if dom_tot > 0
        }
        return AssessmentResult(
            session_id=sess.id,
            candidate_id=sess.candidate_id,
            earned_points=round(earned, 2),
            max_points=total,
            percentage=pct,
            passed=pct >= pass_threshold_pct,
            integrity_flag=sess.tab_switch_count > max_tab_switches,
            domain_breakdown=breakdown,
        )
