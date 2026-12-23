"""Click CLI for SmartHire Enterprise database setup, resume parsing, JD analysis, and diagnostics."""

from __future__ import annotations

import json
from pathlib import Path

import click

from smarthire_enterprise.db.engine import DatabaseEngine
from smarthire_enterprise.services.jobs.jd_analyzer import JobDescriptionAnalyzer
from smarthire_enterprise.services.parsing.entity_extractor import ResumeEntityExtractor
from smarthire_enterprise.services.parsing.extractors import ResumeTextExtractor
from smarthire_enterprise.services.parsing.quality_analyzer import ResumeQualityAnalyzer


@click.group()
@click.version_option(version="2.0.0", prog_name="smarthire-cli")
def cli() -> None:
    """SmartHire Enterprise Operations & Intelligence CLI."""


@cli.command("db-init")
@click.option("--database-url", default="sqlite:///./smarthire_enterprise.db", help="SQLAlchemy DB URL")
def db_init(database_url: str) -> None:
    """Initialize SQLAlchemy ORM schema."""
    engine = DatabaseEngine(database_url)
    engine.create_schema()
    ok, msg = engine.health_check()
    click.echo(json.dumps({"initialized": ok, "detail": msg}))


@cli.command("parse-resume")
@click.argument("file_path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def parse_resume(file_path: Path) -> None:
    """Extract text, entities, and ATS quality score from a resume file."""
    extractor = ResumeTextExtractor()
    doc = extractor.extract_bytes(file_path.name, file_path.read_bytes())
    entities = ResumeEntityExtractor().extract(doc.raw_text)
    quality = ResumeQualityAnalyzer().analyze(doc.raw_text)
    click.echo(
        json.dumps(
            {
                "filename": doc.filename,
                "word_count": doc.word_count,
                "skills": entities.skills,
                "emails": entities.emails,
                "estimated_years_experience": entities.estimated_years_experience,
                "ats_quality_score": quality.overall_score,
            },
            indent=2,
        )
    )


@cli.command("analyze-jd")
@click.option("--title", required=True, help="Job title")
@click.option("--description", required=True, help="Job description text")
def analyze_jd(title: str, description: str) -> None:
    """Lint a job description for inclusivity bias, readability, and skills."""
    res = JobDescriptionAnalyzer().analyze(title, description)
    click.echo(
        json.dumps(
            {
                "readability_score": res.readability_score,
                "inclusivity_score": res.inclusivity_score,
                "extracted_skills": res.extracted_skills,
                "bias_findings": [b.phrase for b in res.bias_findings],
            },
            indent=2,
        )
    )
