"""Unit tests for CandidateCommunicationService."""

from __future__ import annotations

from smarthire_enterprise.services.ats.communications import (
    CandidateCommunicationService,
    MessageTemplate,
)


def test_templated_bulk_comms_and_opt_out() -> None:
    svc = CandidateCommunicationService()
    tpl = svc.register_template(
        MessageTemplate(
            name="Interview Invite",
            subject_template="Next Steps at {company}: {role}",
            body_template="Hi {name}, we would love to schedule your {role} interview.",
        )
    )
    svc.opt_out("c2")

    sent = svc.send_bulk(
        tpl.id,
        [
            ("c1", "c1@dev.io", {"name": "Alex", "company": "TechNova", "role": "Backend Eng"}),
            ("c2", "c2@dev.io", {"name": "Bob", "company": "TechNova", "role": "Backend Eng"}),
        ],
    )
    assert len(sent) == 1
    assert sent[0].subject == "Next Steps at TechNova: Backend Eng"
    assert "Hi Alex" in sent[0].body
    assert len(svc.list_outbox("c1")) == 1
    assert len(svc.list_outbox("c2")) == 0
