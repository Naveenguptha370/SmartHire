"""Bulk CSV and JSON candidate import/export with row-level validation."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass, field

from pydantic import ValidationError as PydanticValidationError

from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.models.enums import AvailabilityStatus
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService


@dataclass(frozen=True, slots=True)
class ImportRowError:
    """Validation error for a specific row in a bulk import."""

    row_number: int
    reason: str


@dataclass
class BulkImportReport:
    """Summary of a bulk candidate import operation."""

    total_rows: int = 0
    imported: list[CandidateProfile] = field(default_factory=list)
    errors: list[ImportRowError] = field(default_factory=list)

    @property
    def imported_count(self) -> int:
        return len(self.imported)

    @property
    def error_count(self) -> int:
        return len(self.errors)


class CandidateImporterExporter:
    """Serializes and deserializes candidate profiles in CSV and JSON formats."""

    CSV_HEADERS: tuple[str, ...] = (
        "id",
        "user_id",
        "full_name",
        "email",
        "headline",
        "location",
        "experience_years",
        "expected_salary",
        "availability",
        "skills",
        "tags",
    )

    def __init__(self, taxonomy: SkillTaxonomyService | None = None) -> None:
        self._taxonomy = taxonomy or SkillTaxonomyService()

    def export_to_csv(self, candidates: list[CandidateProfile]) -> str:
        """Export candidate profiles to RFC 4180 CSV string."""
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=list(self.CSV_HEADERS))
        writer.writeheader()
        for c in candidates:
            writer.writerow(
                {
                    "id": c.id,
                    "user_id": c.user_id,
                    "full_name": c.full_name,
                    "email": str(c.email),
                    "headline": c.headline,
                    "location": c.location,
                    "experience_years": c.experience_years,
                    "expected_salary": c.expected_salary if c.expected_salary is not None else "",
                    "availability": c.availability.value,
                    "skills": ";".join(s.name for s in c.skills),
                    "tags": ";".join(c.tags),
                }
            )
        return buffer.getvalue()

    def export_to_json(self, candidates: list[CandidateProfile], *, indent: int = 2) -> str:
        """Export candidate profiles to formatted JSON."""
        payload = [c.model_dump(mode="json") for c in candidates]
        return json.dumps(payload, indent=indent)

    def import_from_csv(self, csv_content: str, *, tenant_id: str = "default") -> BulkImportReport:
        """Parse and validate candidates from CSV text, collecting row-level errors."""
        report = BulkImportReport()
        reader = csv.DictReader(io.StringIO(csv_content.strip()))
        for idx, row in enumerate(reader, start=1):
            report.total_rows += 1
            try:
                raw_skills = [s.strip() for s in (row.get("skills") or "").split(";") if s.strip()]
                skills = [
                    CandidateSkill(
                        name=self._taxonomy.display_name(s),
                        canonical_name=self._taxonomy.normalize(s),
                        category=self._taxonomy.categorize(s),
                    )
                    for s in raw_skills
                ]
                raw_tags = [t.strip() for t in (row.get("tags") or "").split(";") if t.strip()]
                avail_raw = (row.get("availability") or "ONE_MONTH").strip().upper()
                availability = AvailabilityStatus(avail_raw)
                exp_years = float(row.get("experience_years") or 0.0)
                sal_raw = (row.get("expected_salary") or "").strip()
                expected_salary = int(sal_raw) if sal_raw else None

                profile = CandidateProfile(
                    user_id=(row.get("user_id") or f"imported_usr_{idx}").strip(),
                    full_name=(row.get("full_name") or "").strip(),
                    email=(row.get("email") or "").strip(),
                    headline=(row.get("headline") or "").strip(),
                    location=(row.get("location") or "").strip(),
                    experience_years=exp_years,
                    expected_salary=expected_salary,
                    availability=availability,
                    skills=skills,
                    tags=raw_tags,
                    tenant_id=tenant_id,
                    source="csv_import",
                )
                report.imported.append(profile)
            except (ValueError, PydanticValidationError) as exc:
                report.errors.append(ImportRowError(row_number=idx, reason=str(exc)))
        return report

    def import_from_json(self, json_content: str, *, tenant_id: str = "default") -> BulkImportReport:
        """Parse and validate candidates from a JSON array."""
        report = BulkImportReport()
        try:
            items = json.loads(json_content)
        except json.JSONDecodeError as exc:
            report.errors.append(ImportRowError(row_number=0, reason=f"Invalid JSON: {exc}"))
            return report

        if not isinstance(items, list):
            report.errors.append(ImportRowError(row_number=0, reason="JSON root must be a list"))
            return report

        for idx, item in enumerate(items, start=1):
            report.total_rows += 1
            try:
                if isinstance(item, dict):
                    item.setdefault("tenant_id", tenant_id)
                profile = CandidateProfile.model_validate(item)
                report.imported.append(profile)
            except (ValueError, PydanticValidationError) as exc:
                report.errors.append(ImportRowError(row_number=idx, reason=str(exc)))
        return report
