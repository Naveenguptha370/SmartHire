"""Interviewer workload balancing, competency matching, and shadow pairing."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import ValidationError
from smarthire_enterprise.models.interview import InterviewerProfile, InterviewSession


@dataclass(frozen=True, slots=True)
class PanelRecommendation:
    """Recommended lead and optional shadow interviewer with load metrics."""

    lead_interviewer_id: str
    shadow_interviewer_id: str | None
    lead_weekly_load: int
    matched_competencies: tuple[str, ...]


class InterviewerLoadBalancer:
    """Selects balanced, calibrated interviewers respecting weekly capacity limits."""

    def compute_weekly_loads(
        self,
        sessions: list[InterviewSession],
    ) -> dict[str, int]:
        """Count active interviews per interviewer."""
        loads: dict[str, int] = {}
        for s in sessions:
            for iv_id in s.interviewer_ids:
                loads[iv_id] = loads.get(iv_id, 0) + 1
            if s.shadow_interviewer_id:
                loads[s.shadow_interviewer_id] = loads.get(s.shadow_interviewer_id, 0) + 1
        return loads

    def select_panel(
        self,
        interviewers: list[InterviewerProfile],
        sessions: list[InterviewSession],
        *,
        required_competency: str = "",
        include_shadow: bool = False,
        require_calibrated: bool = True,
    ) -> PanelRecommendation:
        """Pick the lowest-load eligible lead interviewer and optional shadow."""
        loads = self.compute_weekly_loads(sessions)
        comp_low = required_competency.strip().lower()

        eligible: list[tuple[int, int, InterviewerProfile]] = []
        for prof in interviewers:
            current_load = loads.get(prof.user_id, 0)
            if current_load >= prof.max_interviews_per_week:
                continue
            if require_calibrated and not prof.is_calibrated:
                continue
            comps = {c.strip().lower() for c in prof.competencies}
            comp_match = 1 if (not comp_low or comp_low in comps) else 0
            if comp_low and comp_match == 0:
                continue
            eligible.append((current_load, -len(comps), prof))

        if not eligible:
            raise ValidationError("No eligible interviewers available within weekly capacity")

        eligible.sort(key=lambda item: (item[0], item[1]))
        lead = eligible[0][2]

        shadow_id: str | None = None
        if include_shadow:
            for prof in interviewers:
                if prof.user_id == lead.user_id:
                    continue
                if prof.is_shadow_eligible and loads.get(prof.user_id, 0) < prof.max_interviews_per_week:
                    shadow_id = prof.user_id
                    break

        return PanelRecommendation(
            lead_interviewer_id=lead.user_id,
            shadow_interviewer_id=shadow_id,
            lead_weekly_load=loads.get(lead.user_id, 0),
            matched_competencies=tuple(lead.competencies),
        )
