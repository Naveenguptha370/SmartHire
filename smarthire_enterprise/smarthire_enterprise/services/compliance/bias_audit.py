"""AEDT (Automated Employment Decision Tool) bias audit report generator."""

from __future__ import annotations

from smarthire_enterprise.services.analytics.diversity_eeo import (
    EEOAnalyticsService,
    EEOParityReport,
)


class AEDTBiasAuditService:
    """Generates NYC Local Law 144-style bias audit reports for matching/screening tools."""

    def __init__(self, eeo_service: EEOAnalyticsService | None = None) -> None:
        self._eeo = eeo_service or EEOAnalyticsService()

    def run_audit(
        self,
        tool_name: str,
        outcomes_by_group: dict[str, tuple[int, int]],
        *,
        min_cohort_size: int = 5,
    ) -> tuple[EEOParityReport, str]:
        """Run 4/5ths parity evaluation and render a Markdown bias audit summary."""
        parity = self._eeo.evaluate_parity(outcomes_by_group, min_cohort_size=min_cohort_size)
        lines = [
            f"# AEDT Bias Audit Report — {tool_name}",
            "",
            f"- **Highest Selection Rate:** {parity.highest_selection_rate:.2%}",
            f"- **Adverse Impact Detected (< 0.80):** {'YES' if parity.has_adverse_impact else 'NO'}",
            f"- **Privacy-Suppressed Small Cohorts:** {', '.join(parity.suppressed_groups) or 'None'}",
            "",
            "| Cohort | Applicants | Selected | Selection Rate | Impact Ratio | Status |",
            "| --- | ---: | ---: | ---: | ---: | --- |",
        ]
        for c in parity.cohorts:
            status = "FLAGGED" if c.adverse_impact_flag else "PASS"
            lines.append(
                f"| {c.group_label} | {c.applicants} | {c.selected} | "
                f"{c.selection_rate:.2%} | {c.impact_ratio:.3f} | {status} |"
            )
        return parity, "\n".join(lines) + "\n"
