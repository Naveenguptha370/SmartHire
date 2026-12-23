"""GDPR data portability export, PII redaction, and right-to-erasure anonymization."""

from __future__ import annotations

import json
import re

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.candidate import CandidateProfile
from smarthire_enterprise.models.user import UserAccount


class PrivacyGDPRService:
    """Implements PII redaction, GDPR data export, and right-to-erasure anonymization."""

    EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)")
    SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
    IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

    @classmethod
    def redact_pii(cls, text: str) -> str:
        """Mask emails, phone numbers, SSNs, and IPv4 addresses in free text."""
        out = cls.EMAIL_RE.sub("[REDACTED_EMAIL]", text)
        out = cls.PHONE_RE.sub("[REDACTED_PHONE]", out)
        out = cls.SSN_RE.sub("[REDACTED_SSN]", out)
        out = cls.IPV4_RE.sub("[REDACTED_IP]", out)
        return out

    @staticmethod
    def export_data_bundle(
        user: UserAccount,
        profile: CandidateProfile | None,
        applications: list[JobApplication],
    ) -> str:
        """Generate a GDPR Article 20 portable JSON bundle for a candidate."""
        user_data = user.model_dump(mode="json", exclude={"password_hash"})
        profile_data = profile.model_dump(mode="json") if profile else None
        apps_data = [
            a.model_dump(mode="json")
            for a in applications
            if profile is None or a.candidate_id == profile.id
        ]
        return json.dumps(
            {
                "schema_version": "1.0",
                "user": user_data,
                "candidate_profile": profile_data,
                "applications": apps_data,
            },
            indent=2,
            default=str,
        )

    @staticmethod
    def anonymize_for_erasure(
        user: UserAccount,
        profile: CandidateProfile | None,
        *,
        actor_id: str = "gdpr_system",
    ) -> tuple[UserAccount, CandidateProfile | None]:
        """Scrub all PII for GDPR Article 17 erasure while preserving aggregate IDs."""
        anon_email = f"erased_{user.id}@anonymized.example.com"
        user.email = anon_email
        user.full_name = "Anonymized User"
        user.password_hash = ""
        user.is_active = False
        user.soft_delete(actor_id)
        user.touch()

        if profile is not None:
            profile.full_name = "Anonymized Candidate"
            profile.email = anon_email
            profile.headline = ""
            profile.bio = ""
            profile.phone = ""
            profile.location = ""
            profile.linkedin_url = ""
            profile.github_url = ""
            profile.portfolio_url = ""
            profile.soft_delete(actor_id)
            profile.bump_version()
            profile.touch()

        return user, profile
