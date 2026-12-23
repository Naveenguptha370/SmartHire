"""Job board syndication feeds (RSS 2.0 XML, JSON Feed 1.1, and Schema.org JSON-LD)."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import CompanyProfile, JobPosting


class JobSyndicationService:
    """Generates SEO slugs, Schema.org JobPosting JSON-LD, and XML/JSON job feeds."""

    @staticmethod
    def generate_seo_slug(title: str, job_id: str) -> str:
        """Create a URL-safe SEO slug combining job title and short ID."""
        clean = re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-")
        short_id = job_id.split("_")[-1][:8]
        return f"{clean}-{short_id}" if clean else short_id

    def to_schema_org_jsonld(
        self,
        job: JobPosting,
        company: CompanyProfile,
        *,
        base_url: str = "https://smarthire.dev",
    ) -> dict:
        """Build a Schema.org JobPosting JSON-LD object."""
        slug = job.slug or self.generate_seo_slug(job.title, job.id)
        payload: dict = {
            "@context": "https://schema.org/",
            "@type": "JobPosting",
            "title": job.title,
            "description": job.description,
            "datePosted": (job.published_at or job.created_at).date().isoformat(),
            "employmentType": job.employment_type.value,
            "hiringOrganization": {
                "@type": "Organization",
                "name": company.name,
                "sameAs": company.website or f"{base_url}/companies/{company.slug}",
            },
            "jobLocation": {
                "@type": "Place",
                "address": {"@type": "PostalAddress", "addressLocality": job.location},
            },
            "url": f"{base_url}/jobs/{slug}",
        }
        if job.is_remote:
            payload["jobLocationType"] = "TELECOMMUTE"
        if job.expires_at:
            payload["validThrough"] = job.expires_at.date().isoformat()
        if job.salary_min is not None or job.salary_max is not None:
            payload["baseSalary"] = {
                "@type": "MonetaryAmount",
                "currency": job.currency,
                "value": {
                    "@type": "QuantitativeValue",
                    "minValue": job.salary_min,
                    "maxValue": job.salary_max,
                    "unitText": "YEAR",
                },
            }
        return payload

    def export_rss_xml(
        self,
        jobs: list[JobPosting],
        companies: dict[str, CompanyProfile],
        *,
        base_url: str = "https://smarthire.dev",
        feed_title: str = "SmartHire Enterprise Job Feed",
    ) -> str:
        """Generate an RSS 2.0 XML feed containing PUBLISHED jobs."""
        rss = ET.Element("rss", version="2.0")
        channel = ET.SubElement(rss, "channel")
        ET.SubElement(channel, "title").text = feed_title
        ET.SubElement(channel, "link").text = base_url
        ET.SubElement(channel, "description").text = "Open positions syndicated from SmartHire Enterprise"
        ET.SubElement(channel, "lastBuildDate").text = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")

        for job in jobs:
            if job.status != JobStatus.PUBLISHED or job.is_deleted:
                continue
            comp = companies.get(job.company_id)
            slug = job.slug or self.generate_seo_slug(job.title, job.id)
            item = ET.SubElement(channel, "item")
            ET.SubElement(item, "title").text = f"{job.title} - {comp.name if comp else 'Employer'}"
            ET.SubElement(item, "link").text = f"{base_url}/jobs/{slug}"
            ET.SubElement(item, "guid").text = job.id
            ET.SubElement(item, "description").text = job.description[:500]
            ET.SubElement(item, "category").text = job.department

        return ET.tostring(rss, encoding="unicode", xml_declaration=True)

    def export_json_feed(
        self,
        jobs: list[JobPosting],
        companies: dict[str, CompanyProfile],
        *,
        base_url: str = "https://smarthire.dev",
    ) -> str:
        """Generate a JSON Feed 1.1 payload of published jobs."""
        items = []
        for job in jobs:
            if job.status != JobStatus.PUBLISHED or job.is_deleted:
                continue
            comp = companies.get(job.company_id)
            slug = job.slug or self.generate_seo_slug(job.title, job.id)
            items.append(
                {
                    "id": job.id,
                    "url": f"{base_url}/jobs/{slug}",
                    "title": job.title,
                    "company": comp.name if comp else "",
                    "location": job.location,
                    "is_remote": job.is_remote,
                    "employment_type": job.employment_type.value,
                    "date_published": (job.published_at or job.created_at).isoformat(),
                    "tags": [s.skill_name for s in job.skills],
                }
            )
        feed = {
            "version": "https://jsonfeed.org/version/1.1",
            "title": "SmartHire Enterprise Job Feed",
            "home_page_url": base_url,
            "items": items,
        }
        return json.dumps(feed, indent=2)
