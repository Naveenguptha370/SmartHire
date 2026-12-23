"""Resume section segmentation and bullet-point extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum


class ResumeSection(str, Enum):
    """Canonical resume document sections."""

    HEADER = "HEADER"
    SUMMARY = "SUMMARY"
    EXPERIENCE = "EXPERIENCE"
    EDUCATION = "EDUCATION"
    SKILLS = "SKILLS"
    PROJECTS = "PROJECTS"
    CERTIFICATIONS = "CERTIFICATIONS"
    PUBLICATIONS = "PUBLICATIONS"
    AWARDS = "AWARDS"
    LANGUAGES = "LANGUAGES"
    OTHER = "OTHER"


_HEADING_SYNONYMS: dict[ResumeSection, tuple[str, ...]] = {
    ResumeSection.SUMMARY: (
        "summary",
        "professional summary",
        "executive summary",
        "profile",
        "about",
        "about me",
        "objective",
        "career objective",
    ),
    ResumeSection.EXPERIENCE: (
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "career history",
        "work history",
        "relevant experience",
    ),
    ResumeSection.EDUCATION: (
        "education",
        "academic background",
        "academic qualifications",
        "degrees",
        "educational background",
    ),
    ResumeSection.SKILLS: (
        "skills",
        "technical skills",
        "core competencies",
        "competencies",
        "technologies",
        "tech stack",
        "key skills",
        "tools & technologies",
    ),
    ResumeSection.PROJECTS: (
        "projects",
        "key projects",
        "selected projects",
        "personal projects",
        "open source",
    ),
    ResumeSection.CERTIFICATIONS: (
        "certifications",
        "licenses & certifications",
        "certificates",
        "credentials",
        "training & certifications",
    ),
    ResumeSection.PUBLICATIONS: (
        "publications",
        "research",
        "papers",
        "patents",
    ),
    ResumeSection.AWARDS: (
        "awards",
        "honors",
        "honors & awards",
        "achievements",
    ),
    ResumeSection.LANGUAGES: (
        "languages",
        "spoken languages",
    ),
}


@dataclass(frozen=True, slots=True)
class SegmentedResume:
    """Structured representation of a resume split into canonical sections."""

    sections: dict[ResumeSection, str] = field(default_factory=dict)
    section_order: tuple[ResumeSection, ...] = ()
    bullets_by_section: dict[ResumeSection, list[str]] = field(default_factory=dict)

    def get_section(self, section: ResumeSection) -> str:
        """Return text for a section or empty string if absent."""
        return self.sections.get(section, "")


class ResumeSegmenter:
    """Splits raw resume text into canonical sections and bullet items."""

    BULLET_RE = re.compile(r"^(?:[-*•▪◦‣]|\d+[.)])\s+(.+)$")

    def __init__(self) -> None:
        self._heading_map: dict[str, ResumeSection] = {}
        for section, headings in _HEADING_SYNONYMS.items():
            for h in headings:
                self._heading_map[h] = section

    def _detect_heading(self, line: str) -> ResumeSection | None:
        """Return ResumeSection if line is a section heading, else None."""
        stripped = line.strip()
        if not stripped or len(stripped) > 60:
            return None
        cleaned = re.sub(r"^[#*\-_=:\s]+|[#*\-_=:\s]+$", "", stripped).lower()
        return self._heading_map.get(cleaned)

    def segment(self, raw_text: str) -> SegmentedResume:
        """Segment raw resume text into ordered sections and bullet lists."""
        if not raw_text.strip():
            return SegmentedResume()

        buckets: dict[ResumeSection, list[str]] = {ResumeSection.HEADER: []}
        order: list[ResumeSection] = [ResumeSection.HEADER]
        current = ResumeSection.HEADER

        for line in raw_text.splitlines():
            detected = self._detect_heading(line)
            if detected is not None:
                current = detected
                if current not in buckets:
                    buckets[current] = []
                    order.append(current)
                continue
            buckets[current].append(line)

        sections: dict[ResumeSection, str] = {}
        bullets: dict[ResumeSection, list[str]] = {}
        final_order: list[ResumeSection] = []

        for sec in order:
            content = "\n".join(buckets[sec]).strip()
            if content:
                sections[sec] = content
                final_order.append(sec)
                sec_bullets: list[str] = []
                for ln in content.splitlines():
                    m = self.BULLET_RE.match(ln.strip())
                    if m:
                        sec_bullets.append(m.group(1).strip())
                bullets[sec] = sec_bullets

        return SegmentedResume(
            sections=sections,
            section_order=tuple(final_order),
            bullets_by_section=bullets,
        )
