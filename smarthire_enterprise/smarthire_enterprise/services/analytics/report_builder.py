"""Multi-format recruitment report builder (CSV, JSON, Markdown, and HTML)."""

from __future__ import annotations

import csv
import html
import io
import json
from dataclasses import asdict
from typing import Any

from smarthire_enterprise.services.analytics.funnel import FunnelReport
from smarthire_enterprise.services.analytics.sourcing import ChannelAttribution


class ReportBuilderService:
    """Exports structured recruitment analytics into CSV, JSON, Markdown, and HTML."""

    @staticmethod
    def to_json(report_obj: Any, *, indent: int = 2) -> str:
        """Serialize any dataclass report object to formatted JSON."""
        if hasattr(report_obj, "__dataclass_fields__"):
            data = asdict(report_obj)
        elif isinstance(report_obj, list):
            data = [asdict(item) if hasattr(item, "__dataclass_fields__") else item for item in report_obj]
        else:
            data = report_obj
        return json.dumps(data, indent=indent, default=str)

    @staticmethod
    def funnel_to_csv(funnel: FunnelReport) -> str:
        """Render FunnelReport stage metrics as RFC 4180 CSV."""
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(
            [
                "stage",
                "reached_count",
                "conversion_from_previous_pct",
                "cumulative_conversion_pct",
                "drop_off_from_previous",
            ]
        )
        for st in funnel.stages:
            writer.writerow(
                [
                    st.stage.value,
                    st.reached_count,
                    st.conversion_from_previous_pct,
                    st.cumulative_conversion_pct,
                    st.drop_off_from_previous,
                ]
            )
        return buf.getvalue()

    @staticmethod
    def funnel_to_markdown(funnel: FunnelReport, *, title: str = "Hiring Funnel Report") -> str:
        """Render FunnelReport as a GitHub-Flavored Markdown table."""
        lines = [
            f"## {title}",
            "",
            f"- **Total Applications:** {funnel.total_applications}",
            f"- **Hires:** {funnel.hired_count} ({funnel.overall_hire_rate_pct:.2f}%)",
            "",
            "| Stage | Reached | Step Conv % | Cumulative % | Drop-Off |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        for st in funnel.stages:
            lines.append(
                f"| {st.stage.value} | {st.reached_count} | "
                f"{st.conversion_from_previous_pct:.1f}% | "
                f"{st.cumulative_conversion_pct:.1f}% | {st.drop_off_from_previous} |"
            )
        return "\n".join(lines) + "\n"

    @staticmethod
    def sourcing_to_html_table(channels: list[ChannelAttribution]) -> str:
        """Render ChannelAttribution list as an HTML table with XSS-safe escaping."""
        rows = []
        for ch in channels:
            cph = f"${ch.cost_per_hire:,.2f}" if ch.cost_per_hire is not None else "N/A"
            rows.append(
                "<tr>"
                f"<td>{html.escape(ch.source)}</td>"
                f"<td>{ch.applications}</td>"
                f"<td>{ch.shortlisted}</td>"
                f"<td>{ch.hires}</td>"
                f"<td>{ch.avg_match_score:.1f}</td>"
                f"<td>{ch.hire_conversion_pct:.1f}%</td>"
                f"<td>{html.escape(cph)}</td>"
                "</tr>"
            )
        return (
            "<table><thead><tr>"
            "<th>Source</th><th>Applications</th><th>Shortlisted</th>"
            "<th>Hires</th><th>Avg Match</th><th>Hire Rate</th><th>Cost/Hire</th>"
            "</tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )
