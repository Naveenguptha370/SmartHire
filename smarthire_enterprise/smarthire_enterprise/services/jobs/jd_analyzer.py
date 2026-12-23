"""Job description readability, inclusive-language linting, and auto-skill extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass

from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService


@dataclass(frozen=True, slots=True)
class BiasFinding:
    """Flagged exclusionary or biased phrase in a job description."""

    phrase: str
    category: str
    suggestion: str


@dataclass(frozen=True, slots=True)
class JobDescriptionAnalysis:
    """Comprehensive quality, inclusivity, and skill analysis for a job posting."""

    readability_score: float
    inclusivity_score: int
    word_count: int
    extracted_skills: tuple[str, ...]
    bias_findings: tuple[BiasFinding, ...]
    suggestions: tuple[str, ...]


class JobDescriptionAnalyzer:
    """Analyzes job descriptions for clarity, inclusivity, and technical skills."""

    BIAS_RULES: tuple[tuple[str, str, str], ...] = (
        ("rockstar", "hyperbolic_jargon", "Use 'experienced engineer' or 'high-impact contributor'."),
        ("ninja", "hyperbolic_jargon", "Use 'specialist' or 'senior practitioner'."),
        ("guru", "hyperbolic_jargon", "Use 'subject-matter expert'."),
        ("guys", "gendered_language", "Use 'team' or 'folks'."),
        ("he/she", "gendered_language", "Use gender-neutral 'they/their'."),
        ("young and energetic", "age_bias", "Focus on role outcomes rather than age-coded traits."),
        ("digital native", "age_bias", "Specify concrete tool proficiency instead."),
        ("recent graduate only", "age_bias", "State required skill level rather than graduation recency."),
        ("work hard play hard", "culture_exclusion", "Describe actual team collaboration and expectations."),
    )

    def __init__(self, taxonomy: SkillTaxonomyService | None = None) -> None:
        self._taxonomy = taxonomy or SkillTaxonomyService()

    @staticmethod
    def _estimate_syllables(word: str) -> int:
        cleaned = re.sub(r"[^a-z]", "", word.lower())
        if not cleaned:
            return 0
        groups = re.findall(r"[aeiouy]+", cleaned)
        count = len(groups)
        if cleaned.endswith("e") and count > 1:
            count -= 1
        return max(1, count)

    def compute_readability(self, text: str) -> float:
        """Compute Flesch Reading Ease approximation clamped to [0, 100]."""
        sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
        words = re.findall(r"[A-Za-z]+", text)
        if not words or not sentences:
            return 0.0
        syllables = sum(self._estimate_syllables(w) for w in words)
        asl = len(words) / len(sentences)
        asw = syllables / len(words)
        score = 206.835 - 1.015 * asl - 84.6 * asw
        return round(max(0.0, min(100.0, score)), 2)

    def analyze(self, title: str, description: str, requirements: str = "") -> JobDescriptionAnalysis:
        """Analyze a job description for inclusivity, readability, and skills."""
        full_text = f"{title}\n{description}\n{requirements}".strip()
        lower_text = full_text.lower()
        words = full_text.split()
        word_count = len(words)

        findings: list[BiasFinding] = []
        for phrase, cat, suggestion in self.BIAS_RULES:
            if re.search(rf"\b{re.escape(phrase)}\b", lower_text):
                findings.append(BiasFinding(phrase=phrase, category=cat, suggestion=suggestion))

        inclusivity_score = max(0, 100 - len(findings) * 18)
        readability = self.compute_readability(full_text)
        extracted = tuple(self._taxonomy.extract_from_text(full_text))

        suggestions: list[str] = []
        if word_count < 80:
            suggestions.append("Expand job description to 150-600 words with clear responsibilities.")
        if word_count > 900:
            suggestions.append("Consider condensing the job description to improve candidate completion.")
        if not extracted:
            suggestions.append("Include explicit technical or domain skills to improve match accuracy.")
        if findings:
            suggestions.append(f"Replace {len(findings)} potentially exclusionary phrase(s).")
        if readability < 35.0 and word_count > 20:
            suggestions.append("Simplify long sentences to improve readability.")

        return JobDescriptionAnalysis(
            readability_score=readability,
            inclusivity_score=inclusivity_score,
            word_count=word_count,
            extracted_skills=extracted,
            bias_findings=tuple(findings),
            suggestions=tuple(suggestions),
        )
