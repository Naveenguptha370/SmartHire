"""Candidate communication templates, safe rendering, and bulk outreach dispatcher."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.models.base import generate_id


@dataclass
class MessageTemplate:
    """Reusable email/in-app message template with `{placeholder}` variables."""

    name: str
    subject_template: str
    body_template: str
    category: str = "stage_update"
    id: str = field(default_factory=lambda: generate_id("tpl"))


@dataclass
class OutboundMessage:
    """Rendered and queued/dispatched candidate communication."""

    recipient_id: str
    recipient_email: str
    subject: str
    body: str
    template_id: str | None = None
    id: str = field(default_factory=lambda: generate_id("msg"))
    status: str = "SENT"
    sent_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class CandidateCommunicationService:
    """Renders message templates and dispatches candidate communications."""

    VAR_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")

    def __init__(self) -> None:
        self._templates: dict[str, MessageTemplate] = {}
        self._outbox: list[OutboundMessage] = []
        self._opted_out_ids: set[str] = set()

    def register_template(self, template: MessageTemplate) -> MessageTemplate:
        """Store a message template."""
        self._templates[template.id] = template
        return template

    def opt_out(self, candidate_id: str) -> None:
        """Record candidate opt-out from bulk outreach."""
        self._opted_out_ids.add(candidate_id)

    @classmethod
    def render(cls, template_str: str, variables: dict[str, str]) -> str:
        """Safely substitute `{key}` placeholders."""
        return cls.VAR_RE.sub(lambda m: str(variables.get(m.group(1), m.group(0))), template_str)

    def send_from_template(
        self,
        template_id: str,
        *,
        recipient_id: str,
        recipient_email: str,
        variables: dict[str, str] | None = None,
    ) -> OutboundMessage | None:
        """Render and dispatch a message unless recipient has opted out."""
        if recipient_id in self._opted_out_ids:
            return None
        if template_id not in self._templates:
            raise NotFoundError(f"MessageTemplate {template_id} not found")
        tpl = self._templates[template_id]
        vars_map = variables or {}
        msg = OutboundMessage(
            recipient_id=recipient_id,
            recipient_email=recipient_email,
            subject=self.render(tpl.subject_template, vars_map),
            body=self.render(tpl.body_template, vars_map),
            template_id=tpl.id,
        )
        self._outbox.append(msg)
        return msg

    def send_bulk(
        self,
        template_id: str,
        recipients: list[tuple[str, str, dict[str, str]]],
    ) -> list[OutboundMessage]:
        """Dispatch templated messages to multiple (id, email, vars) tuples."""
        sent: list[OutboundMessage] = []
        for cid, email, vars_map in recipients:
            res = self.send_from_template(
                template_id,
                recipient_id=cid,
                recipient_email=email,
                variables=vars_map,
            )
            if res is not None:
                sent.append(res)
        return sent

    def list_outbox(self, recipient_id: str | None = None) -> list[OutboundMessage]:
        """Return dispatched messages, optionally filtered by recipient."""
        if recipient_id:
            return [m for m in self._outbox if m.recipient_id == recipient_id]
        return list(self._outbox)
