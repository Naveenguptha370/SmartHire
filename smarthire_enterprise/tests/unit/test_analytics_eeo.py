"""Unit tests for EEOAnalyticsService."""

from __future__ import annotations

from smarthire_enterprise.services.analytics.diversity_eeo import EEOAnalyticsService


def test_eeo_four_fifths_rule_and_privacy_suppression() -> None:
    svc = EEOAnalyticsService()
    report = svc.evaluate_parity(
        {
            "Group_A": (100, 40),  # 0.40
            "Group_B": (100, 35),  # 0.35 -> ratio 0.875 (pass)
            "Group_C": (50, 10),   # 0.20 -> ratio 0.500 (adverse impact)
            "Group_Small": (3, 1), # suppressed
        },
        min_cohort_size=5,
    )
    assert report.suppressed_groups == ("Group_Small",)
    assert report.has_adverse_impact is True
    by_g = {c.group_label: c for c in report.cohorts}
    assert by_g["Group_B"].adverse_impact_flag is False
    assert by_g["Group_C"].adverse_impact_flag is True
