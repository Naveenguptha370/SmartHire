"""Deterministic resume entity extraction (contact, URLs, degrees, dates, skills)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService
from smarthire_enterprise.services.parsing.segmenter import ResumeSection, ResumeSegmenter


@dataclass(frozen=True, slots=True)
class ParsedResumeEntities:
    """Structured entities extracted from a resume document."""

    emails: tuple[str, ...] = ()
    phones: tuple[str, ...] = ()
    linkedin_url: str = ""
    github_url: str = ""
    other_urls: tuple[str, ...] = ()
    skills: tuple[str, ...] = ()
    degrees: tuple[str, ...] = ()
    gpa: float | None = None
    estimated_years_experience: float = 0.0
    date_spans: tuple[tuple[int, int], ...] = field(default_factory=tuple)


class ResumeEntityExtractor:
    """Extracts structured entities from resume text without paid external APIs."""

    EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)")
    URL_RE = re.compile(r"https?://[^\s<>\"')\]]+")
    GPA_RE = re.compile(r"\bGPA[:\s]+([0-4]\.\d{1,2})\b", re.IGNORECASE)
    YEAR_RANGE_RE = re.compile(
        r"\b(19\d{2}|20[0-3]\d)\s*(?:-|–|—|to)\s*(19\d{2}|20[0-3]\d|present|current|now)\b",
        re.IGNORECASE,
    )
    EXPLICIT_YEARS_RE = re.compile(r"\b(\d{1,2})\+?\s+years?\s+(?:of\s+)?experience\b", re.IGNORECASE)
    DEGREE_PATTERNS: tuple[str, ...] = (
        r"\b(?:Ph\.?D\.?|Doctorate)\b[^,\n]*",
        r"\b(?:M\.?S\.?|Master(?:'s)?(?:\s+of\s+\w+)?|MBA|M\.?Tech)\b[^,\n]*",
        r"\b(?:B\.?S\.?|B\.?A\.?|Bachelor(?:'s)?(?:\s+of\s+\w+)?|B\.?Tech|B\.?E\.?)\b[^,\n]*",
    )

    def __init__(
        self,
        taxonomy: SkillTaxonomyService | None = None,
        segmenter: ResumeSegmenter | None = None,
    ) -> None:
        self._taxonomy = taxonomy or SkillTaxonomyService()
        self._segmenter = segmenter or ResumeSegmenter()

    def extract(self, raw_text: str, *, reference_year: int | None = None) -> ParsedResumeEntities:
        """Extract all structured entities from raw resume text."""
        if not raw_text.strip():
            return ParsedResumeEntities()

        current_year = reference_year or date.today().year
        emails = tuple(dict.fromkeys(self.EMAIL_RE.findall(raw_text)))
        phones = tuple(dict.fromkeys(p.strip() for p in self.PHONE_RE.findall(raw_text)))

        urls = list(dict.fromkeys(self.URL_RE.findall(raw_text)))
        linkedin_url = ""
        github_url = ""
        other_urls: list[str] = []
        for url in urls:
            low = url.lower()
            if "linkedin.com" in low and not linkedin_url:
                linkedin_url = url
            elif "github.com" in low and not github_url:
                github_url = url
            else:
                other_urls.append(url)

        skills = tuple(self._taxonomy.extract_from_text(raw_text))

        segmented = self._segmenter.segment(raw_text)
        edu_text = segmented.get_section(ResumeSection.EDUCATION) or raw_text
        degrees: list[str] = []
        for pat in self.DEGREE_PATTERNS:
            for match in re.findall(pat, edu_text, flags=re.IGNORECASE):
                cleaned = match.strip(" .,-")
                if cleaned and cleaned not in degrees:
                    degrees.append(cleaned)

        gpa_match = self.GPA_RE.search(edu_text)
        gpa = float(gpa_match.group(1)) if gpa_match else None

        exp_text = segmented.get_section(ResumeSection.EXPERIENCE) or raw_text
        spans: list[tuple[int, int]] = []
        for start_s, end_s in self.YEAR_RANGE_RE.findall(exp_text):
            start_y = int(start_s)
            end_y = current_year if end_s.lower() in {"present", "current", "now"} else int(end_s)
            if 1970 <= start_y <= end_y <= current_year + 1:
                spans.append((start_y, end_y))

        est_years = self._estimate_years(raw_text, spans)

        return ParsedResumeEntities(
            emails=emails,
            phones=phones,
            linkedin_url=linkedin_url,
            github_url=github_url,
            other_urls=tuple(other_urls),
            skills=skills,
            degrees=tuple(degrees),
            gpa=gpa,
            estimated_years_experience=est_years,
            date_spans=tuple(spans),
        )

    def _estimate_years(self, raw_text: str, spans: list[tuple[int, int]]) -> float:
        explicit = [int(m) for m in self.EXPLICIT_YEARS_RE.findall(raw_text)]
        span_years = 0
        if spans:
            sorted_spans = sorted(spans)
            merged: list[list[int]] = [[sorted_spans[0][0], sorted_spans[0][1]]]
            for s, e in sorted_spans[1:]:
                if s <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], e)
                else:
                    merged.append([s, e])
            span_years = sum(max(1, e - s) for s, e in merged)
        best = max([span_years, *explicit]) if (explicit or span_years) else 0
        return float(min(best, 50))
