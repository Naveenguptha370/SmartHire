"""Unit tests for ResumeSegmenter."""

from __future__ import annotations

from smarthire_enterprise.services.parsing.segmenter import ResumeSection, ResumeSegmenter

SAMPLE_RESUME = """
Alex Mercer
alex@candidate.dev | Austin, TX

## Professional Summary
Staff Python Engineer with 8 years building distributed recruitment systems.

## Technical Skills
- Python, FastAPI, PostgreSQL, Docker, Kubernetes

## Work Experience
Senior Engineer | TechNova (2021 - Present)
- Architected async resume parsing pipeline
- Reduced query latency by 45%

## Education
B.S. Computer Science, UT Austin (2013 - 2017)

## Certifications
- AWS Certified Solutions Architect
"""


def test_segment_resume_sections_and_bullets() -> None:
    segmenter = ResumeSegmenter()
    seg = segmenter.segment(SAMPLE_RESUME)

    assert seg.section_order == (
        ResumeSection.HEADER,
        ResumeSection.SUMMARY,
        ResumeSection.SKILLS,
        ResumeSection.EXPERIENCE,
        ResumeSection.EDUCATION,
        ResumeSection.CERTIFICATIONS,
    )
    assert "Alex Mercer" in seg.get_section(ResumeSection.HEADER)
    assert len(seg.bullets_by_section[ResumeSection.EXPERIENCE]) == 2
    assert "Reduced query latency by 45%" in seg.bullets_by_section[ResumeSection.EXPERIENCE]
    assert seg.get_section(ResumeSection.AWARDS) == ""
