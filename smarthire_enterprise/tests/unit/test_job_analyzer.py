"""Unit tests for JobDescriptionAnalyzer."""

from __future__ import annotations

from smarthire_enterprise.services.jobs.jd_analyzer import JobDescriptionAnalyzer


def test_jd_bias_linting_and_skill_extraction() -> None:
    analyzer = JobDescriptionAnalyzer()
    biased = analyzer.analyze(
        "Python Rockstar Ninja",
        "We need a young and energetic coding guru for our guys team. Must know Python and Docker.",
    )
    assert biased.inclusivity_score < 50
    assert len(biased.bias_findings) >= 4
    assert "python" in biased.extracted_skills
    assert "docker" in biased.extracted_skills

    clean = analyzer.analyze(
        "Senior Backend Engineer",
        (
            "Join our engineering team to build reliable REST APIs with Python, FastAPI, and PostgreSQL. "
            "You will collaborate with product managers, write automated tests with pytest, and deploy services on Kubernetes."
        ),
    )
    assert clean.inclusivity_score == 100
    assert clean.bias_findings == ()
    assert "fastapi" in clean.extracted_skills
    assert clean.readability_score > 0
