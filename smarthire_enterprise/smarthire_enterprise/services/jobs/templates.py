"""Reusable job description templates, variable interpolation, and job cloning."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from smarthire_enterprise.core.exceptions import NotFoundError
from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.models.enums import EmploymentType, JobStatus
from smarthire_enterprise.models.job import JobPosting, JobSkillRequirement


@dataclass
class JobTemplate:
    """Standardized job template for rapid, consistent requisition publishing."""

    name: str
    department: str
    title_template: str
    description_template: str
    requirements_template: str = ""
    responsibilities_template: str = ""
    default_skills: tuple[str, ...] = ()
    default_employment_type: EmploymentType = EmploymentType.FULL_TIME
    default_salary_min: int | None = None
    default_salary_max: int | None = None
    id: str = field(default_factory=lambda: generate_id("jtp"))


class JobTemplateService:
    """Manages job templates and instantiates or clones JobPosting entities."""

    VAR_PATTERN = re.compile(r"\{([a-zA-Z0-9_]+)\}")

    def __init__(self) -> None:
        self._templates: dict[str, JobTemplate] = {}

    def register_template(self, template: JobTemplate) -> JobTemplate:
        """Save a reusable job template."""
        self._templates[template.id] = template
        return template

    def get_template(self, template_id: str) -> JobTemplate:
        """Fetch a template by ID."""
        if template_id not in self._templates:
            raise NotFoundError(f"JobTemplate {template_id} not found")
        return self._templates[template_id]

    def list_templates(self, department: str | None = None) -> list[JobTemplate]:
        """List templates optionally filtered by department."""
        items = list(self._templates.values())
        if department:
            dept_low = department.strip().lower()
            items = [t for t in items if t.department.lower() == dept_low]
        return items

    @classmethod
    def render_text(cls, template_str: str, variables: dict[str, str]) -> str:
        """Safely interpolate `{var}` placeholders without raising on unknown keys."""
        def _replace(match: re.Match[str]) -> str:
            key = match.group(1)
            return str(variables.get(key, match.group(0)))

        return cls.VAR_PATTERN.sub(_replace, template_str)

    def instantiate_job(
        self,
        template_id: str,
        *,
        company_id: str,
        recruiter_id: str,
        location: str,
        variables: dict[str, str] | None = None,
        is_remote: bool = False,
        tenant_id: str = "default",
    ) -> JobPosting:
        """Create a draft JobPosting from a registered template."""
        tpl = self.get_template(template_id)
        vars_map = variables or {}
        skills = [JobSkillRequirement(skill_name=s, is_required=True) for s in tpl.default_skills]
        return JobPosting(
            company_id=company_id,
            recruiter_id=recruiter_id,
            department=tpl.department,
            title=self.render_text(tpl.title_template, vars_map),
            description=self.render_text(tpl.description_template, vars_map),
            requirements=self.render_text(tpl.requirements_template, vars_map),
            responsibilities=self.render_text(tpl.responsibilities_template, vars_map),
            location=location,
            is_remote=is_remote,
            employment_type=tpl.default_employment_type,
            salary_min=tpl.default_salary_min,
            salary_max=tpl.default_salary_max,
            skills=skills,
            status=JobStatus.DRAFT,
            tenant_id=tenant_id,
        )

    @staticmethod
    def clone_job(source: JobPosting, *, new_recruiter_id: str | None = None) -> JobPosting:
        """Clone an existing JobPosting into a fresh DRAFT with reset counters."""
        return source.model_copy(
            update={
                "id": generate_id("job"),
                "recruiter_id": new_recruiter_id or source.recruiter_id,
                "status": JobStatus.DRAFT,
                "views_count": 0,
                "applications_count": 0,
                "published_at": None,
                "version": 1,
            }
        )
