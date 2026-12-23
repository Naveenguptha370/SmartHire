"""Unit tests for PrivacyGDPRService."""

from __future__ import annotations

import json

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.candidate import CandidateProfile
from smarthire_enterprise.models.user import UserAccount
from smarthire_enterprise.services.security.privacy_gdpr import PrivacyGDPRService


def test_gdpr_redaction_export_and_erasure() -> None:
    raw = "Email me at alex@dev.io, phone 555-123-4567, SSN 123-45-6789, IP 192.168.1.10"
    redacted = PrivacyGDPRService.redact_pii(raw)
    assert "alex@dev.io" not in redacted
    assert "123-45-6789" not in redacted
    assert "[REDACTED_IP]" in redacted

    user = UserAccount(email="alex@dev.io", full_name="Alex Mercer", password_hash="secret")
    profile = CandidateProfile(user_id=user.id, full_name="Alex Mercer", email="alex@dev.io", phone="555-111-2222")
    app = JobApplication(job_id="j1", candidate_id=profile.id)

    bundle = json.loads(PrivacyGDPRService.export_data_bundle(user, profile, [app]))
    assert "password_hash" not in bundle["user"]
    assert len(bundle["applications"]) == 1

    PrivacyGDPRService.anonymize_for_erasure(user, profile)
    assert user.is_deleted is True
    assert user.full_name == "Anonymized User"
    assert profile.phone == ""
    assert profile.is_deleted is True
