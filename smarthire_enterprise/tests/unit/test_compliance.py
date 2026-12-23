"""Unit tests for SOC2ComplianceService and AEDTBiasAuditService."""

from __future__ import annotations

from smarthire_enterprise.core.config import Settings
from smarthire_enterprise.models.enums import AuditAction
from smarthire_enterprise.services.compliance.bias_audit import AEDTBiasAuditService
from smarthire_enterprise.services.compliance.soc2_controls import SOC2ComplianceService
from smarthire_enterprise.services.security.audit_chain import AuditChainService


def test_soc2_controls_and_aedt_bias_audit() -> None:
    settings = Settings(environment="testing")
    audit = AuditChainService()
    audit.record(actor_id="adm_1", action=AuditAction.LOGIN, entity_type="user", entity_id="adm_1")

    soc2 = SOC2ComplianceService().evaluate(settings, audit, retention_configured=True)
    assert soc2.compliance_score_pct == 100.0
    assert soc2.passed_count == soc2.total_controls

    parity, md = AEDTBiasAuditService().run_audit(
        "SmartHire Local Matcher v2",
        {"Cohort_A": (100, 40), "Cohort_B": (100, 36)},
    )
    assert parity.has_adverse_impact is False
    assert "PASS" in md
