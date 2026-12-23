"""Unit tests for SkillTaxonomyService."""

from __future__ import annotations

from smarthire_enterprise.models.candidate import CandidateSkill
from smarthire_enterprise.models.enums import ProficiencyLevel, SkillCategory
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService


def test_normalize_and_categorize() -> None:
    svc = SkillTaxonomyService()
    assert svc.normalize("k8s") == "kubernetes"
    assert svc.normalize("ReactJS") == "react"
    assert svc.normalize("Py") == "python"
    assert svc.normalize("postgres") == "postgresql"
    assert svc.categorize("k8s") == SkillCategory.CLOUD_DEVOPS
    assert svc.categorize("pytorch") == SkillCategory.DATA_AI
    assert svc.display_name("k8s") == "Kubernetes"


def test_taxonomy_similarity() -> None:
    svc = SkillTaxonomyService()
    assert svc.compute_taxonomy_similarity("python", "py") == 1.0
    assert svc.compute_taxonomy_similarity("FastAPI", "Python") == 0.65
    assert svc.compute_taxonomy_similarity("Docker", "Kubernetes") == 0.65
    assert svc.compute_taxonomy_similarity("Python", "Leadership") == 0.0


def test_extract_from_text() -> None:
    svc = SkillTaxonomyService()
    text = (
        "Senior Backend Engineer skilled in Python, FastAPI, PostgreSQL, "
        "Docker, k8s, and GitHub Actions for CI/CD. Familiar with ReactJS and C++."
    )
    extracted = svc.extract_from_text(text)
    assert "python" in extracted
    assert "fastapi" in extracted
    assert "postgresql" in extracted
    assert "kubernetes" in extracted
    assert "react" in extracted
    assert "c++" in extracted


def test_merge_candidate_skills() -> None:
    svc = SkillTaxonomyService()
    existing = [
        CandidateSkill(name="py", proficiency=ProficiencyLevel.INTERMEDIATE, years_used=2.0),
        CandidateSkill(name="Docker", proficiency=ProficiencyLevel.BEGINNER, years_used=1.0),
    ]
    incoming = [
        CandidateSkill(name="Python", proficiency=ProficiencyLevel.EXPERT, years_used=5.0, verified=True),
        CandidateSkill(name="k8s", proficiency=ProficiencyLevel.ADVANCED, years_used=3.0),
    ]
    merged = svc.merge_candidate_skills(existing, incoming)
    by_name = {s.canonical_name: s for s in merged}
    assert len(by_name) == 3
    assert by_name["python"].proficiency == ProficiencyLevel.EXPERT
    assert by_name["python"].years_used == 5.0
    assert by_name["python"].verified is True
    assert by_name["kubernetes"].name == "Kubernetes"
