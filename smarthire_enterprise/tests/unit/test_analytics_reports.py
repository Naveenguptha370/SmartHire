"""Unit tests for ReportBuilderService."""

from __future__ import annotations

import json

from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.services.analytics.funnel import FunnelReport, StageFunnelMetric
from smarthire_enterprise.services.analytics.report_builder import ReportBuilderService
from smarthire_enterprise.services.analytics.sourcing import ChannelAttribution


def test_report_builder_csv_json_markdown_html() -> None:
    builder = ReportBuilderService()
    funnel = FunnelReport(
        total_applications=10,
        hired_count=2,
        overall_hire_rate_pct=20.0,
        stages=(
            StageFunnelMetric(ApplicationStage.APPLIED, 10, 100.0, 100.0, 0),
            StageFunnelMetric(ApplicationStage.HIRED, 2, 20.0, 20.0, 8),
        ),
        top_rejection_reasons={"Skill gap": 5},
    )

    csv_out = builder.funnel_to_csv(funnel)
    assert "APPLIED,10,100.0,100.0,0" in csv_out

    md_out = builder.funnel_to_markdown(funnel)
    assert "| HIRED | 2 |" in md_out

    json_out = json.loads(builder.to_json(funnel))
    assert json_out["hired_count"] == 2

    html_out = builder.sourcing_to_html_table(
        [ChannelAttribution("referral<script>", 4, 3, 1, 88.0, 25.0, 1000.0, 1000.0)]
    )
    assert "&lt;script&gt;" in html_out
    assert "$1,000.00" in html_out
