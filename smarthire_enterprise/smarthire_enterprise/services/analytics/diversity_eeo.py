"""Anonymized EEO/diversity pipeline parity and EEOC 4/5ths adverse-impact analytics."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CohortSelectionRate:
    """Anonymized selection rate for a demographic group."""

    group_label: str
    applicants: int
    selected: int
    selection_rate: float
    impact_ratio: float
    adverse_impact_flag: bool


@dataclass(frozen=True, slots=True)
class EEOParityReport:
    """Aggregated EEO parity report with privacy suppression for small cohorts."""

    highest_selection_rate: float
    cohorts: tuple[CohortSelectionRate, ...]
    suppressed_groups: tuple[str, ...]
    has_adverse_impact: bool


class EEOAnalyticsService:
    """Evaluates anonymized hiring parity using the EEOC 4/5ths (0.80) rule."""

    FOUR_FIFTHS_THRESHOLD: float = 0.80

    def evaluate_parity(
        self,
        outcomes_by_group: dict[str, tuple[int, int]],
        *,
        min_cohort_size: int = 5,
    ) -> EEOParityReport:
        """
        Evaluate selection parity across groups.

        `outcomes_by_group` maps anonymized group_label -> (total_applicants, selected_count).
        Groups smaller than `min_cohort_size` are suppressed to protect candidate privacy.
        """
        eligible: dict[str, tuple[int, int, float]] = {}
        suppressed: list[str] = []

        for group, (total, selected) in sorted(outcomes_by_group.items()):
            if total < min_cohort_size or total <= 0:
                suppressed.append(group)
                continue
            rate = selected / total
            eligible[group] = (total, selected, rate)

        if not eligible:
            return EEOParityReport(
                highest_selection_rate=0.0,
                cohorts=(),
                suppressed_groups=tuple(suppressed),
                has_adverse_impact=False,
            )

        max_rate = max(v[2] for v in eligible.values())
        cohorts: list[CohortSelectionRate] = []
        any_adverse = False

        for group, (total, selected, rate) in eligible.items():
            ratio = (rate / max_rate) if max_rate > 0 else 1.0
            adverse = max_rate > 0 and ratio < self.FOUR_FIFTHS_THRESHOLD
            if adverse:
                any_adverse = True
            cohorts.append(
                CohortSelectionRate(
                    group_label=group,
                    applicants=total,
                    selected=selected,
                    selection_rate=round(rate, 4),
                    impact_ratio=round(ratio, 4),
                    adverse_impact_flag=adverse,
                )
            )

        return EEOParityReport(
            highest_selection_rate=round(max_rate, 4),
            cohorts=tuple(cohorts),
            suppressed_groups=tuple(suppressed),
            has_adverse_impact=any_adverse,
        )
