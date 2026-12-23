"""Deterministic enterprise demo dataset generator and SQLAlchemy database seeder."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from smarthire_enterprise.db.engine import (
    ApplicationORM,
    CandidateORM,
    DatabaseEngine,
    InterviewORM,
    JobORM,
    UserORM,
)
from smarthire_enterprise.models.ats import EmploymentOffer, JobApplication, StageHistoryEntry
from smarthire_enterprise.models.candidate import (
    CandidateProfile,
    CandidateSkill,
    EducationRecord,
    WorkExperience,
)
from smarthire_enterprise.models.enums import (
    ApplicationStage,
    AvailabilityStatus,
    EmploymentType,
    InterviewMode,
    InterviewStatus,
    JobStatus,
    OfferStatus,
    ProficiencyLevel,
    UserRole,
)
from smarthire_enterprise.models.interview import InterviewSession
from smarthire_enterprise.models.job import CompanyProfile, JobPosting, JobSkillRequirement
from smarthire_enterprise.models.user import UserAccount
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService


@dataclass(frozen=True, slots=True)
class SeedDataset:
    """Complete deterministic in-memory and ORM-ready enterprise dataset."""

    companies: list[CompanyProfile]
    users: list[UserAccount]
    candidates: list[CandidateProfile]
    jobs: list[JobPosting]
    applications: list[JobApplication]
    interviews: list[InterviewSession]
    offers: list[EmploymentOffer]


class EnterpriseDatasetSeeder:
    """Generates reproducible, realistic multi-tenant recruitment datasets."""

    SKILL_POOLS: tuple[tuple[str, ...], ...] = (
        ("Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "Redis", "pytest"),
        ("TypeScript", "React", "Next.js", "Node.js", "Express.js", "SQLite", "Tailwind CSS"),
        ("Python", "PyTorch", "scikit-learn", "Pandas", "NumPy", "NLP", "AWS"),
        ("Go", "Kubernetes", "Terraform", "AWS", "Linux", "Microservices", "CI/CD"),
        ("Java", "Spring Boot", "PostgreSQL", "Apache Kafka", "Docker", "System Design"),
    )

    CITIES: tuple[str, ...] = (
        "Austin, TX",
        "San Francisco, CA",
        "Seattle, WA",
        "New York, NY",
        "Boston, MA",
        "Chicago, IL",
        "Remote",
    )

    SOURCES: tuple[str, ...] = ("direct", "referral", "linkedin", "github", "university")

    def __init__(self, seed: int = 42) -> None:
        self._rng = random.Random(seed)
        self._taxonomy = SkillTaxonomyService()

    def generate(
        self,
        *,
        num_companies: int = 3,
        num_jobs_per_company: int = 5,
        num_candidates: int = 25,
        tenant_id: str = "default",
    ) -> SeedDataset:
        """Build a reproducible enterprise dataset with realistic relationships."""
        now = datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)
        companies: list[CompanyProfile] = []
        users: list[UserAccount] = []
        recruiters_by_company: dict[str, str] = {}

        # Admin user
        admin = UserAccount(
            email="admin@smarthire.dev",
            full_name="Platform Admin",
            role=UserRole.ADMIN,
            tenant_id=tenant_id,
            is_verified=True,
        )
        users.append(admin)

        company_names = ["TechNova", "CloudScale", "DataPulse", "QuantumGrid", "FinCore"]
        industries = ["Cloud Software", "AI Infrastructure", "Data Engineering", "FinTech", "Security"]

        for i in range(num_companies):
            cname = company_names[i % len(company_names)]
            comp = CompanyProfile(
                name=f"{cname} {i + 1}" if i >= len(company_names) else cname,
                slug=f"{cname.lower()}-{i + 1}",
                industry=industries[i % len(industries)],
                headquarters=self.CITIES[i % len(self.CITIES)],
                verified=True,
                tenant_id=tenant_id,
            )
            companies.append(comp)

            rec = UserAccount(
                email=f"recruiter{i + 1}@{comp.slug}.dev",
                full_name=f"Recruiter {comp.name}",
                role=UserRole.RECRUITER,
                tenant_id=tenant_id,
                is_verified=True,
            )
            users.append(rec)
            recruiters_by_company[comp.id] = rec.id

        jobs: list[JobPosting] = []
        role_titles = [
            "Senior Python Backend Engineer",
            "Full Stack TypeScript Engineer",
            "Staff Machine Learning Engineer",
            "Cloud Platform & Kubernetes Architect",
            "Principal Distributed Systems Engineer",
        ]

        for comp in companies:
            rec_id = recruiters_by_company[comp.id]
            for j in range(num_jobs_per_company):
                skill_set = self.SKILL_POOLS[j % len(self.SKILL_POOLS)]
                title = role_titles[j % len(role_titles)]
                sal_min = 120000 + (j % 4) * 20000
                job = JobPosting(
                    company_id=comp.id,
                    recruiter_id=rec_id,
                    department="Engineering" if j % 2 == 0 else "Data & AI",
                    title=title,
                    description=(
                        f"Join {comp.name} as a {title} working with {', '.join(skill_set[:4])}. "
                        "Design scalable, observable, and resilient services."
                    ),
                    location=self.CITIES[(j + 1) % len(self.CITIES)],
                    is_remote=(j % 2 == 0),
                    employment_type=EmploymentType.FULL_TIME,
                    salary_min=sal_min,
                    salary_max=sal_min + 40000,
                    experience_min=float(2 + (j % 5)),
                    status=JobStatus.PUBLISHED,
                    skills=[
                        JobSkillRequirement(skill_name=s, is_required=(idx < 4))
                        for idx, s in enumerate(skill_set)
                    ],
                    published_at=now - timedelta(days=15 + j * 3),
                    expires_at=now + timedelta(days=30),
                    views_count=50 + j * 25,
                    tenant_id=tenant_id,
                )
                jobs.append(job)

        candidates: list[CandidateProfile] = []
        for c in range(num_candidates):
            email = f"candidate{c + 1}@example.com"
            u = UserAccount(
                email=email,
                full_name=f"Candidate {c + 1}",
                role=UserRole.CANDIDATE,
                tenant_id=tenant_id,
                is_verified=True,
            )
            users.append(u)

            pool = self.SKILL_POOLS[c % len(self.SKILL_POOLS)]
            chosen = pool[: 4 + (c % 3)]
            exp_years = float(1 + (c % 9))
            cand = CandidateProfile(
                user_id=u.id,
                full_name=u.full_name,
                email=email,
                headline=f"{chosen[0]} & {chosen[1]} Engineer",
                bio=f"Software engineer with {int(exp_years)} years building production {chosen[0]} systems.",
                location=self.CITIES[c % len(self.CITIES)],
                open_to_remote=True,
                experience_years=exp_years,
                expected_salary=115000 + (c % 6) * 15000,
                availability=AvailabilityStatus.IMMEDIATE if c % 3 == 0 else AvailabilityStatus.ONE_MONTH,
                skills=[
                    CandidateSkill(
                        name=self._taxonomy.display_name(s),
                        canonical_name=self._taxonomy.normalize(s),
                        category=self._taxonomy.categorize(s),
                        proficiency=ProficiencyLevel.ADVANCED if idx < 2 else ProficiencyLevel.INTERMEDIATE,
                        years_used=max(1.0, exp_years - idx * 0.5),
                    )
                    for idx, s in enumerate(chosen)
                ],
                experiences=[
                    WorkExperience(
                        company=f"TechCorp {c % 5 + 1}",
                        title="Software Engineer",
                        start_date=date(2020, 1, 1),
                        is_current=True,
                    )
                ],
                education=[
                    EducationRecord(
                        institution="State University",
                        degree="B.S. Computer Science",
                        start_year=2015,
                        end_year=2019,
                    )
                ],
                source=self.SOURCES[c % len(self.SOURCES)],
                tenant_id=tenant_id,
            )
            candidates.append(cand)

        applications: list[JobApplication] = []
        interviews: list[InterviewSession] = []
        offers: list[EmploymentOffer] = []

        for idx, cand in enumerate(candidates):
            target_job = jobs[idx % len(jobs)]
            stage_roll = idx % 5
            applied_at = now - timedelta(days=12 - (idx % 6))
            history = [
                StageHistoryEntry(
                    from_stage=None,
                    to_stage=ApplicationStage.APPLIED,
                    actor_id=cand.id,
                    entered_at=applied_at,
                )
            ]
            current_stage = ApplicationStage.APPLIED
            if stage_roll >= 1:
                history.append(
                    StageHistoryEntry(
                        from_stage=ApplicationStage.APPLIED,
                        to_stage=ApplicationStage.SCREENING,
                        actor_id=target_job.recruiter_id,
                        entered_at=applied_at + timedelta(days=1),
                    )
                )
                current_stage = ApplicationStage.SCREENING
            if stage_roll >= 2:
                history.append(
                    StageHistoryEntry(
                        from_stage=ApplicationStage.SCREENING,
                        to_stage=ApplicationStage.TECHNICAL_INTERVIEW,
                        actor_id=target_job.recruiter_id,
                        entered_at=applied_at + timedelta(days=3),
                    )
                )
                current_stage = ApplicationStage.TECHNICAL_INTERVIEW
            if stage_roll == 4:
                history.append(
                    StageHistoryEntry(
                        from_stage=ApplicationStage.TECHNICAL_INTERVIEW,
                        to_stage=ApplicationStage.HIRED,
                        actor_id=target_job.recruiter_id,
                        entered_at=applied_at + timedelta(days=8),
                    )
                )
                current_stage = ApplicationStage.HIRED

            app = JobApplication(
                job_id=target_job.id,
                candidate_id=cand.id,
                stage=current_stage,
                stage_entered_at=history[-1].entered_at,
                match_score=round(65.0 + (idx % 30), 2),
                source=cand.source,
                stage_history=history,
                tenant_id=tenant_id,
            )
            applications.append(app)
            target_job.applications_count += 1

            if stage_roll >= 2:
                iv = InterviewSession(
                    application_id=app.id,
                    job_id=target_job.id,
                    candidate_id=cand.id,
                    interviewer_ids=[target_job.recruiter_id],
                    mode=InterviewMode.VIDEO,
                    status=InterviewStatus.COMPLETED if stage_roll == 4 else InterviewStatus.SCHEDULED,
                    scheduled_start_utc=now + timedelta(days=2, hours=idx % 6),
                    scheduled_end_utc=now + timedelta(days=2, hours=(idx % 6) + 1),
                    tenant_id=tenant_id,
                )
                interviews.append(iv)

            if stage_roll == 4:
                offers.append(
                    EmploymentOffer(
                        application_id=app.id,
                        job_id=target_job.id,
                        candidate_id=cand.id,
                        base_salary=target_job.salary_min or 140000,
                        bonus_target_pct=10.0,
                        start_date_iso="2026-08-01",
                        expires_at=now + timedelta(days=14),
                        status=OfferStatus.ACCEPTED,
                        tenant_id=tenant_id,
                    )
                )

        return SeedDataset(
            companies=companies,
            users=users,
            candidates=candidates,
            jobs=jobs,
            applications=applications,
            interviews=interviews,
            offers=offers,
        )

    def seed_database(self, db: DatabaseEngine, dataset: SeedDataset | None = None) -> SeedDataset:
        """Persist a SeedDataset into the SQLAlchemy database."""
        data = dataset or self.generate()
        db.create_schema()
        with db.session_scope() as session:
            for u in data.users:
                session.merge(
                    UserORM(
                        id=u.id,
                        email=str(u.email),
                        full_name=u.full_name,
                        password_hash=u.password_hash,
                        role=u.role.value,
                        tenant_id=u.tenant_id,
                    )
                )
            for c in data.candidates:
                session.merge(
                    CandidateORM(
                        id=c.id,
                        user_id=c.user_id,
                        full_name=c.full_name,
                        email=str(c.email),
                        headline=c.headline,
                        location=c.location,
                        experience_years=c.experience_years,
                        expected_salary=c.expected_salary,
                        skills_json=json.dumps([s.name for s in c.skills]),
                        tenant_id=c.tenant_id,
                    )
                )
            for j in data.jobs:
                session.merge(
                    JobORM(
                        id=j.id,
                        company_id=j.company_id,
                        recruiter_id=j.recruiter_id,
                        department=j.department,
                        title=j.title,
                        description=j.description,
                        location=j.location,
                        is_remote=j.is_remote,
                        employment_type=j.employment_type.value,
                        salary_min=j.salary_min,
                        salary_max=j.salary_max,
                        status=j.status.value,
                        skills_json=json.dumps([s.skill_name for s in j.skills]),
                        tenant_id=j.tenant_id,
                    )
                )
            for a in data.applications:
                session.merge(
                    ApplicationORM(
                        id=a.id,
                        job_id=a.job_id,
                        candidate_id=a.candidate_id,
                        stage=a.stage.value,
                        match_score=a.match_score,
                        source=a.source,
                        tenant_id=a.tenant_id,
                    )
                )
            for iv in data.interviews:
                session.merge(
                    InterviewORM(
                        id=iv.id,
                        application_id=iv.application_id,
                        job_id=iv.job_id,
                        candidate_id=iv.candidate_id,
                        mode=iv.mode.value,
                        status=iv.status.value,
                        scheduled_start_utc=iv.scheduled_start_utc,
                        scheduled_end_utc=iv.scheduled_end_utc,
                        tenant_id=iv.tenant_id,
                    )
                )
        return data
