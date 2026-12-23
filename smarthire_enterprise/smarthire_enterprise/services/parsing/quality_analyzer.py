"""Resume quality, ATS-readiness, action-verb, and impact metrics analyzer."""

from __future__ import annotations

import re
from dataclasses import dataclass

from smarthire_enterprise.services.parsing.entity_extractor import ResumeEntityExtractor
from smarthire_enterprise.services.parsing.segmenter import ResumeSection, ResumeSegmenter


@dataclass(frozen=True, slots=True)
class ResumeQualityReport:
    """Detailed resume quality and ATS-readiness scorecard."""

    overall_score: int
    section_score: int
    impact_score: int
    ats_readiness_score: int
    action_verbs_found: tuple[str, ...]
    quantified_achievements: int
    word_count: int
    suggestions: tuple[str, ...]


class ResumeQualityAnalyzer:
    """Evaluates resumes for ATS compatibility, structure, and measurable impact."""

    STRONG_ACTION_VERBS: frozenset[str] = frozenset(
        {
            "architected",
            "automated",
            "built",
            "created",
            "delivered",
            "designed",
            "developed",
            "drove",
            "engineered",
            "established",
            "executed",
            "implemented",
            "improved",
            "increased",
            "launched",
            "led",
            "mentored",
            "migrated",
            "optimized",
            "orchestrated",
            "reduced",
            "refactored",
            "scaled",
            "shipped",
            "spearheaded",
            "streamlined",
        }
    )

    QUANTIFIED_RE = re.compile(r"\b\d+(?:\.\d+)?%|\$\d+[kKmMbB]?|\b\d+x\b|\b\d{2,}\+?\b")

    def __init__(
        self,
        segmenter: ResumeSegmenter | None = None,
        entity_extractor: ResumeEntityExtractor | None = None,
    ) -> None:
        self._segmenter = segmenter or ResumeSegmenter()
        self._entities = entity_extractor or ResumeEntityExtractor()

    def analyze(self, raw_text: str) -> ResumeQualityReport:
        """Analyze raw resume text and return an ATS-readiness & quality report."""
        words = raw_text.split()
        word_count = len(words)
        segmented = self._segmenter.segment(raw_text)
        entities = self._entities.extract(raw_text)
        suggestions: list[str] = []

        # 1. Section score (0-35)
        required_sections = (
            ResumeSection.EXPERIENCE,
            ResumeSection.EDUCATION,
            ResumeSection.SKILLS,
        )
        present = sum(1 for sec in required_sections if segmented.get_section(sec))
        section_score = int((present / len(required_sections)) * 30)
        if segmented.get_section(ResumeSection.SUMMARY):
            section_score += 5
        else:
            suggestions.append("Add a concise Professional Summary section.")
        if present < len(required_sections):
            suggestions.append("Include clear Experience, Education, and Skills headings.")

        # 2. Impact score (0-35): action verbs + quantified achievements
        tokens = {re.sub(r"[^a-z]", "", w.lower()) for w in words}
        verbs_found = sorted(tokens & self.STRONG_ACTION_VERBS)
        quantified_hits = len(self.QUANTIFIED_RE.findall(raw_text))

        verb_pts = min(20, len(verbs_found) * 4)
        metric_pts = min(15, quantified_hits * 5)
        impact_score = verb_pts + metric_pts
        if len(verbs_found) < 3:
            suggestions.append("Start bullet points with strong action verbs (e.g., Architected, Optimized).")
        if quantified_hits < 2:
            suggestions.append("Quantify achievements with metrics (e.g., 'reduced latency by 40%').")

        # 3. ATS readiness score (0-30): contact info, skills, ideal length
        ats_score = 0
        if entities.emails:
            ats_score += 8
        else:
            suggestions.append("Include a valid email address in the header.")
        if entities.phones:
            ats_score += 5
        if len(entities.skills) >= 5:
            ats_score += 10
        else:
            suggestions.append("List at least 5 relevant technical/domain skills.")
        if 150 <= word_count <= 1200:
            ats_score += 7
        elif word_count < 150:
            ats_score += 2
            suggestions.append("Resume is very brief; expand on project impact and responsibilities.")
        else:
            ats_score += 4
            suggestions.append("Resume exceeds 1,200 words; consider tightening to 1-2 pages.")

        overall = min(100, section_score + impact_score + ats_score)
        return ResumeQualityReport(
            overall_score=overall,
            section_score=section_score,
            impact_score=impact_score,
            ats_readiness_score=ats_score,
            action_verbs_found=tuple(verbs_found),
            quantified_achievements=quantified_hits,
            word_count=word_count,
            suggestions=tuple(suggestions),
        )
