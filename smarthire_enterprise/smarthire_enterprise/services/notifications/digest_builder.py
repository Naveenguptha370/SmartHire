"""Daily and weekly notification digest builder in Markdown and HTML."""

from __future__ import annotations

import html

from smarthire_enterprise.services.notifications.dispatcher import NotificationItem


class DigestBuilderService:
    """Compiles unread notifications into structured Markdown or HTML digests."""

    @staticmethod
    def build_markdown_digest(
        recipient_name: str,
        items: list[NotificationItem],
        *,
        period_label: str = "Daily Digest",
    ) -> str:
        """Render a clean Markdown summary of notifications."""
        if not items:
            return f"# {period_label} for {recipient_name}\n\nNo new notifications.\n"
        lines = [f"# {period_label} for {recipient_name}", "", f"You have **{len(items)}** notification(s):", ""]
        for it in items:
            lines.append(f"- **[{it.priority}] {it.title}** — {it.body}")
        return "\n".join(lines) + "\n"

    @staticmethod
    def build_html_digest(
        recipient_name: str,
        items: list[NotificationItem],
        *,
        period_label: str = "Daily Digest",
    ) -> str:
        """Render an XSS-escaped HTML email digest."""
        header = f"<h2>{html.escape(period_label)} for {html.escape(recipient_name)}</h2>"
        if not items:
            return f"{header}<p>No new notifications.</p>"
        lis = "".join(
            f"<li><strong>[{html.escape(it.priority)}] {html.escape(it.title)}</strong>: {html.escape(it.body)}</li>"
            for it in items
        )
        return f"{header}<ul>{lis}</ul>"
