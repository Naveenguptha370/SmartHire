"""RFC 5545 iCalendar (.ics) invite and cancellation generator for interviews."""

from __future__ import annotations

from datetime import datetime, timezone

from smarthire_enterprise.models.interview import InterviewSession


class ICSInviteGenerator:
    """Generates RFC 5545 compliant .ics calendar invites and cancellations."""

    @staticmethod
    def _format_utc(dt: datetime) -> str:
        utc_dt = dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        return utc_dt.strftime("%Y%m%dT%H%M%SZ")

    @staticmethod
    def _escape(value: str) -> str:
        return (
            value.replace("\\", "\\\\")
            .replace("\n", "\\n")
            .replace(";", "\\;")
            .replace(",", "\\,")
        )

    def generate_invite(
        self,
        session: InterviewSession,
        *,
        organizer_email: str = "recruiting@smarthire.dev",
        attendee_emails: list[str] | None = None,
        reminder_minutes: int = 15,
        method: str = "REQUEST",
    ) -> str:
        """Render a complete VCALENDAR payload for an InterviewSession."""
        uid = f"{session.id}@smarthire.dev"
        now_str = self._format_utc(datetime.now(timezone.utc))
        start_str = self._format_utc(session.scheduled_start_utc)
        end_str = self._format_utc(session.scheduled_end_utc)

        loc = session.meeting_link or session.location or "Online Video"
        desc_parts = [f"Interview Mode: {session.mode.value}"]
        if session.meeting_link:
            desc_parts.append(f"Join URL: {session.meeting_link}")
        if session.notes:
            desc_parts.append(f"Notes: {session.notes}")
        description = self._escape("\n".join(desc_parts))

        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//SmartHire Enterprise//Interview Scheduler//EN",
            "CALSCALE:GREGORIAN",
            f"METHOD:{method.upper()}",
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{now_str}",
            f"DTSTART:{start_str}",
            f"DTEND:{end_str}",
            f"SEQUENCE:{session.version}",
            f"SUMMARY:{self._escape(session.title)}",
            f"DESCRIPTION:{description}",
            f"LOCATION:{self._escape(loc)}",
            f"ORGANIZER;CN=SmartHire Recruiting:mailto:{organizer_email}",
            f"STATUS:{'CANCELLED' if method.upper() == 'CANCEL' else 'CONFIRMED'}",
        ]

        for email in attendee_emails or []:
            lines.append(f"ATTENDEE;RSVP=TRUE;PARTSTAT=NEEDS-ACTION:mailto:{email.strip()}")

        if method.upper() != "CANCEL" and reminder_minutes > 0:
            lines.extend(
                [
                    "BEGIN:VALARM",
                    "ACTION:DISPLAY",
                    f"DESCRIPTION:Reminder: {self._escape(session.title)}",
                    f"TRIGGER:-PT{reminder_minutes}M",
                    "END:VALARM",
                ]
            )

        lines.extend(["END:VEVENT", "END:VCALENDAR"])
        return "\r\n".join(lines) + "\r\n"
