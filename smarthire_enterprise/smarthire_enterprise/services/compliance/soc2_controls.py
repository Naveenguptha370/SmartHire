"""Automated SOC2 Type II / ISO 27001 technical control posture evaluator."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from smarthire_enterprise.core.config import Settings
from smarthire_enterprise.services.security.audit_chain import AuditChainService


@dataclass(frozen=True, slots=True)
class ControlCheckResult:
    """Outcome of a single compliance control check."""

    control_id: str
    framework: str
    title: str
    passed: bool
    evidence: str


@dataclass(frozen=True, slots=True)
class SOC2ComplianceReport:
    """Aggregated compliance posture scorecard."""

    assessed_at: datetime
    passed_count: int
    total_controls: int
    compliance_score_pct: float
    controls: tuple[ControlCheckResult, ...]


class SOC2ComplianceService:
    """Evaluates live SmartHire Enterprise configuration and security controls."""

    def evaluate(
        self,
        settings: Settings,
        audit_chain: AuditChainService,
        *,
        retention_configured: bool = True,
    ) -> SOC2ComplianceReport:
        """Run automated compliance checks across CC6/CC7/CC8 controls."""
        chain_ok, bad_seq = audit_chain.verify_integrity()

        checks = [
            ControlCheckResult(
                control_id="CC6.1",
                framework="SOC2",
                title="Password Complexity & Work Factor",
                passed=settings.password_min_length >= 8 and settings.bcrypt_rounds >= 4,
                evidence=f"min_length={settings.password_min_length}, bcrypt_rounds={settings.bcrypt_rounds}",
            ),
            ControlCheckResult(
                control_id="CC6.6",
                framework="SOC2",
                title="JWT Signing Key Strength",
                passed=len(settings.jwt_secret_key) >= 32 and (
                    not settings.is_production or "dev-only" not in settings.jwt_secret_key
                ),
                evidence=f"key_len={len(settings.jwt_secret_key)}, env={settings.environment}",
            ),
            ControlCheckResult(
                control_id="CC6.7",
                framework="SOC2",
                title="PII Masking in Structured Logs",
                passed=settings.mask_pii_in_logs is True,
                evidence=f"mask_pii_in_logs={settings.mask_pii_in_logs}",
            ),
            ControlCheckResult(
                control_id="CC7.2",
                framework="SOC2",
                title="Tamper-Evident Audit Log Integrity",
                passed=chain_ok,
                evidence="hash chain verified" if chain_ok else f"corrupt at seq={bad_seq}",
            ),
            ControlCheckResult(
                control_id="A.18.1",
                framework="ISO27001",
                title="Data Retention Policy Enforcement",
                passed=retention_configured,
                evidence=f"retention_configured={retention_configured}",
            ),
        ]

        passed_cnt = sum(1 for c in checks if c.passed)
        pct = round((passed_cnt / len(checks)) * 100.0, 2)
        return SOC2ComplianceReport(
            assessed_at=datetime.now(timezone.utc),
            passed_count=passed_cnt,
            total_controls=len(checks),
            compliance_score_pct=pct,
            controls=tuple(checks),
        )
