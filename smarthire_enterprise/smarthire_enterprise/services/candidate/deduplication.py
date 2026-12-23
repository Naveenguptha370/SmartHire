"""Candidate deduplication, fuzzy identity matching, and profile merging."""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher

from smarthire_enterprise.models.candidate import CandidateProfile
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService


@dataclass(frozen=True, slots=True)
class DuplicateMatch:
    """Represents a potential duplicate pair of candidate profiles."""

    primary_id: str
    duplicate_id: str
    confidence: float
    signals: tuple[str, ...]


class CandidateDeduplicationService:
    """Detects duplicate candidate profiles and merges them without data loss."""

    def __init__(self, taxonomy: SkillTaxonomyService | None = None) -> None:
        self._taxonomy = taxonomy or SkillTaxonomyService()

    @staticmethod
    def normalize_email(email: str, *, strip_plus_tag: bool = True) -> str:
        """Normalize email address for duplicate comparison."""
        local, _, domain = email.strip().lower().partition("@")
        if strip_plus_tag and "+" in local:
            local = local.split("+", 1)[0]
        if domain in {"gmail.com", "googlemail.com"}:
            local = local.replace(".", "")
        return f"{local}@{domain}" if domain else local

    @staticmethod
    def normalize_phone(phone: str) -> str:
        """Strip non-digits and return last 10 digits if available."""
        digits = re.sub(r"\D", "", phone)
        if len(digits) >= 10:
            return digits[-10:]
        return digits

    @staticmethod
    def normalize_url(url: str) -> str:
        """Normalize LinkedIn/GitHub URLs to lowercase host+path without trailing slash."""
        cleaned = url.strip().lower()
        cleaned = re.sub(r"^https?://(www\.)?", "", cleaned)
        return cleaned.rstrip("/")

    @staticmethod
    def name_similarity(name_a: str, name_b: str) -> float:
        """Compute fuzzy similarity in [0.0, 1.0] between two full names."""
        a = re.sub(r"\s+", " ", name_a.strip().lower())
        b = re.sub(r"\s+", " ", name_b.strip().lower())
        if not a or not b:
            return 0.0
        if a == b:
            return 1.0
        seq_ratio = SequenceMatcher(None, a, b).ratio()
        tokens_a = set(a.split())
        tokens_b = set(b.split())
        jaccard = len(tokens_a & tokens_b) / len(tokens_a | tokens_b)
        return round(0.6 * seq_ratio + 0.4 * jaccard, 4)

    def score_pair(self, a: CandidateProfile, b: CandidateProfile) -> DuplicateMatch | None:
        """Score two candidate profiles for duplicate likelihood."""
        signals: list[str] = []
        score = 0.0

        if self.normalize_email(a.email) == self.normalize_email(b.email):
            signals.append("email_match")
            score += 0.70

        phone_a = self.normalize_phone(a.phone)
        phone_b = self.normalize_phone(b.phone)
        if phone_a and phone_b and phone_a == phone_b:
            signals.append("phone_match")
            score += 0.50

        if a.linkedin_url and b.linkedin_url:
            if self.normalize_url(a.linkedin_url) == self.normalize_url(b.linkedin_url):
                signals.append("linkedin_match")
                score += 0.60

        if a.github_url and b.github_url:
            if self.normalize_url(a.github_url) == self.normalize_url(b.github_url):
                signals.append("github_match")
                score += 0.55

        name_sim = self.name_similarity(a.full_name, b.full_name)
        if name_sim >= 0.85:
            signals.append("name_similarity")
            score += 0.30 * name_sim

        confidence = min(1.0, round(score, 4))
        if not signals:
            return None
        return DuplicateMatch(
            primary_id=a.id,
            duplicate_id=b.id,
            confidence=confidence,
            signals=tuple(signals),
        )

    def find_duplicates(
        self,
        candidates: list[CandidateProfile],
        *,
        threshold: float = 0.65,
    ) -> list[DuplicateMatch]:
        """Find all candidate pairs whose duplicate confidence meets threshold."""
        matches: list[DuplicateMatch] = []
        for i in range(len(candidates)):
            for j in range(i + 1, len(candidates)):
                result = self.score_pair(candidates[i], candidates[j])
                if result and result.confidence >= threshold:
                    matches.append(result)
        matches.sort(key=lambda m: m.confidence, reverse=True)
        return matches

    def merge_profiles(
        self,
        primary: CandidateProfile,
        secondary: CandidateProfile,
    ) -> CandidateProfile:
        """Merge secondary profile into primary, keeping richest data and bumping version."""
        merged_skills = self._taxonomy.merge_candidate_skills(primary.skills, secondary.skills)

        seen_exp = {(e.company.lower(), e.title.lower(), e.start_date) for e in primary.experiences}
        merged_exp = list(primary.experiences)
        for exp in secondary.experiences:
            key = (exp.company.lower(), exp.title.lower(), exp.start_date)
            if key not in seen_exp:
                seen_exp.add(key)
                merged_exp.append(exp)

        seen_edu = {(e.institution.lower(), e.degree.lower(), e.start_year) for e in primary.education}
        merged_edu = list(primary.education)
        for edu in secondary.education:
            key = (edu.institution.lower(), edu.degree.lower(), edu.start_year)
            if key not in seen_edu:
                seen_edu.add(key)
                merged_edu.append(edu)

        seen_certs = {(c.name.lower(), c.issuer.lower()) for c in primary.certifications}
        merged_certs = list(primary.certifications)
        for cert in secondary.certifications:
            key = (cert.name.lower(), cert.issuer.lower())
            if key not in seen_certs:
                seen_certs.add(key)
                merged_certs.append(cert)

        merged_tags = list(dict.fromkeys([*primary.tags, *secondary.tags]))
        merged_types = list(
            dict.fromkeys([*primary.preferred_employment_types, *secondary.preferred_employment_types])
        )

        updated = primary.model_copy(
            update={
                "headline": primary.headline or secondary.headline,
                "bio": primary.bio if len(primary.bio) >= len(secondary.bio) else secondary.bio,
                "phone": primary.phone or secondary.phone,
                "location": primary.location or secondary.location,
                "linkedin_url": primary.linkedin_url or secondary.linkedin_url,
                "github_url": primary.github_url or secondary.github_url,
                "portfolio_url": primary.portfolio_url or secondary.portfolio_url,
                "experience_years": max(primary.experience_years, secondary.experience_years),
                "expected_salary": primary.expected_salary or secondary.expected_salary,
                "skills": merged_skills,
                "experiences": merged_exp,
                "education": merged_edu,
                "certifications": merged_certs,
                "tags": merged_tags,
                "preferred_employment_types": merged_types,
            }
        )
        updated.bump_version()
        updated.touch()
        return updated
