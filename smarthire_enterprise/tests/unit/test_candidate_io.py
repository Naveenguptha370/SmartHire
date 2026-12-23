"""Unit tests for CandidateImporterExporter."""

from __future__ import annotations

from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.services.candidate.importer_exporter import CandidateImporterExporter


def test_csv_roundtrip_and_row_validation() -> None:
    io_svc = CandidateImporterExporter()
    c1 = CandidateProfile(
        user_id="u1",
        full_name="Alex Mercer",
        email="alex@dev.io",
        headline="Backend Eng",
        location="Austin, TX",
        experience_years=5.0,
        expected_salary=145000,
        skills=[CandidateSkill(name="Python"), CandidateSkill(name="Docker")],
        tags=["backend"],
    )
    csv_text = io_svc.export_to_csv([c1])
    report = io_svc.import_from_csv(csv_text, tenant_id="acme")
    assert report.total_rows == 1
    assert report.imported_count == 1
    assert report.error_count == 0
    assert report.imported[0].tenant_id == "acme"
    assert report.imported[0].skill_names() == {"python", "docker"}

    bad_csv = "full_name,email,experience_years\nGood User,good@dev.io,3\nBad User,not-an-email,2\n"
    rep2 = io_svc.import_from_csv(bad_csv)
    assert rep2.total_rows == 2
    assert rep2.imported_count == 1
    assert rep2.error_count == 1
    assert rep2.errors[0].row_number == 2


def test_json_roundtrip() -> None:
    io_svc = CandidateImporterExporter()
    c1 = CandidateProfile(user_id="u1", full_name="Priya Nair", email="priya@dev.io")
    raw_json = io_svc.export_to_json([c1])
    report = io_svc.import_from_json(raw_json)
    assert report.imported_count == 1
    assert report.imported[0].full_name == "Priya Nair"
