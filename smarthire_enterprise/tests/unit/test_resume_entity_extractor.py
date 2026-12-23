"""Unit tests for ResumeEntityExtractor."""

from __future__ import annotations

from smarthire_enterprise.services.parsing.entity_extractor import ResumeEntityExtractor

SAMPLE_TEXT = """
Priya Nair
Email: priya.nair@dev.io | Phone: +1 (415) 555-0199
https://www.linkedin.com/in/priyanair | https://github.com/priyanair

Summary
Staff ML Engineer with 7+ years of experience building NLP pipelines.

Skills
Python, PyTorch, scikit-learn, FastAPI, Docker, Kubernetes

Experience
Staff ML Engineer, CloudScale (2022 - Present)
Senior Data Scientist, DataCorp (2019 - 2022)

Education
M.S. in Computer Science, Stanford University (2017 - 2019)
GPA: 3.92
"""


def test_entity_extraction() -> None:
    extractor = ResumeEntityExtractor()
    entities = extractor.extract(SAMPLE_TEXT, reference_year=2026)

    assert entities.emails == ("priya.nair@dev.io",)
    assert len(entities.phones) == 1
    assert "linkedin.com/in/priyanair" in entities.linkedin_url
    assert "github.com/priyanair" in entities.github_url
    assert "python" in entities.skills
    assert "pytorch" in entities.skills
    assert entities.gpa == 3.92
    assert entities.estimated_years_experience == 7.0
    assert any("M.S." in d for d in entities.degrees)
