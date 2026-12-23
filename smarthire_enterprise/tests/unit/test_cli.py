"""Unit tests for SmartHire Enterprise Click CLI."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from smarthire_enterprise.cli.main import cli


def test_cli_commands(tmp_path: Path) -> None:
    runner = CliRunner()

    db_res = runner.invoke(cli, ["db-init", "--database-url", "sqlite:///:memory:"])
    assert db_res.exit_code == 0
    assert json.loads(db_res.output)["initialized"] is True

    resume_file = tmp_path / "sample.txt"
    resume_file.write_text("Alex Mercer\nalex@dev.io\nSkills\nPython, FastAPI, Docker\n", encoding="utf-8")
    parse_res = runner.invoke(cli, ["parse-resume", str(resume_file)])
    assert parse_res.exit_code == 0
    parsed = json.loads(parse_res.output)
    assert "python" in parsed["skills"]

    jd_res = runner.invoke(
        cli,
        ["analyze-jd", "--title", "Backend Engineer", "--description", "Build FastAPI and Kubernetes services."],
    )
    assert jd_res.exit_code == 0
    assert "fastapi" in json.loads(jd_res.output)["extracted_skills"]
