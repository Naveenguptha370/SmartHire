"""Unit tests for AuditChainService."""

from __future__ import annotations

from smarthire_enterprise.models.enums import AuditAction
from smarthire_enterprise.services.security.audit_chain import AuditChainService


def test_tamper_evident_audit_chain() -> None:
    svc = AuditChainService()
    e1 = svc.record(actor_id="u1", action=AuditAction.LOGIN, entity_type="user", entity_id="u1", tenant_id="t1")
    e2 = svc.record(actor_id="u1", action=AuditAction.CREATE, entity_type="job", entity_id="j1", tenant_id="t1")

    assert e2.prev_hash == e1.entry_hash
    ok, bad_seq = svc.verify_integrity()
    assert ok is True and bad_seq is None
    assert len(svc.query(entity_type="job")) == 1

    # Simulate tampering
    e1.metadata["tampered"] = True
    ok2, bad_seq2 = svc.verify_integrity()
    assert ok2 is False
    assert bad_seq2 == 1
