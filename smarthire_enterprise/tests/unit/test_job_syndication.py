"""Unit tests for JobSyndicationService."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET

from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import CompanyProfile, JobPosting, JobSkillRequirement
from smarthire_enterprise.services.jobs.syndication import JobSyndicationService


def test_syndication_feeds_and_schema_org() -> None:
    svc = JobSyndicationService()
    comp = CompanyProfile(name="TechNova", slug="technova", industry="Software", website="https://technova.dev")
    pub_job = JobPosting(
        company_id=comp.id,
        recruiter_id="rec_1",
        title="Staff Python Engineer",
        description="Build distributed microservices and ML pipelines with Python and FastAPI.",
        location="Austin, TX",
        is_remote=True,
        salary_min=160000,
        salary_max=200000,
        status=JobStatus.PUBLISHED,
        skills=[JobSkillRequirement(skill_name="Python")],
    )
    draft_job = JobPosting(
        company_id=comp.id,
        recruiter_id="rec_1",
        title="Draft Role",
        description="Not published yet and should not appear in public feeds.",
        location="Austin, TX",
        status=JobStatus.DRAFT,
    )

    ld = svc.to_schema_org_jsonld(pub_job, comp)
    assert ld["@type"] == "JobPosting"
    assert ld["jobLocationType"] == "TELECOMMUTE"
    assert ld["baseSalary"]["currency"] == "USD"

    xml_str = svc.export_rss_xml([pub_job, draft_job], {comp.id: comp})
    root = ET.fromstring(xml_str)
    items = root.findall("./channel/item")
    assert len(items) == 1
    assert "Staff Python Engineer" in (items[0].findtext("title") or "")

    feed = json.loads(svc.export_json_feed([pub_job, draft_job], {comp.id: comp}))
    assert len(feed["items"]) == 1
    assert feed["items"][0]["tags"] == ["Python"]
