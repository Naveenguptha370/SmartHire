"""Shared application state container wiring all SmartHire Enterprise services."""

from __future__ import annotations

from smarthire_enterprise.core.config import Settings, get_settings
from smarthire_enterprise.db.cache import TTLLRUCache
from smarthire_enterprise.db.engine import DatabaseEngine
from smarthire_enterprise.db.search_index import InvertedSearchIndex
from smarthire_enterprise.models.ats import EmploymentOffer, JobApplication
from smarthire_enterprise.models.candidate import CandidateProfile
from smarthire_enterprise.models.job import CompanyProfile, JobPosting
from smarthire_enterprise.models.user import UserAccount
from smarthire_enterprise.services.analytics.executive_summary import ExecutiveAnalyticsService
from smarthire_enterprise.services.analytics.report_builder import ReportBuilderService
from smarthire_enterprise.services.ats.automation_rules import ATSAutomationEngine
from smarthire_enterprise.services.ats.offer_manager import OfferManagerService
from smarthire_enterprise.services.ats.pipeline_engine import ATSPipelineEngine
from smarthire_enterprise.services.ats.sla_monitor import SLABottleneckMonitor
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService
from smarthire_enterprise.services.candidate.workflow import CandidateWorkflowService
from smarthire_enterprise.services.enterprise.admin_console import EnterpriseAdminConsoleService
from smarthire_enterprise.services.interviews.calendar_ics import ICSInviteGenerator
from smarthire_enterprise.services.interviews.scheduler import InterviewSchedulerService
from smarthire_enterprise.services.interviews.scorecards import ScorecardService
from smarthire_enterprise.services.jobs.jd_analyzer import JobDescriptionAnalyzer
from smarthire_enterprise.services.jobs.lifecycle import JobLifecycleService
from smarthire_enterprise.services.matching.recommender import BidirectionalRecommender
from smarthire_enterprise.services.parsing.extractors import ResumeTextExtractor
from smarthire_enterprise.services.parsing.quality_analyzer import ResumeQualityAnalyzer
from smarthire_enterprise.services.security.passwords import PasswordService
from smarthire_enterprise.services.security.rate_limiter import TokenBucketRateLimiter
from smarthire_enterprise.services.security.rbac import RBACPolicyEngine
from smarthire_enterprise.services.security.tokens import TokenService


class AppState:
    """In-process service registry for FastAPI dependency injection."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.db = DatabaseEngine(self.settings.database_url, echo=self.settings.db_echo)
        self.db.create_schema()
        self.cache = TTLLRUCache(
            max_entries=self.settings.cache_max_entries,
            default_ttl_seconds=float(self.settings.cache_ttl_seconds),
        )
        self.search_index = InvertedSearchIndex()

        # In-memory domain stores for fast API operations & integration tests
        self.users: dict[str, UserAccount] = {}
        self.candidates: dict[str, CandidateProfile] = {}
        self.companies: dict[str, CompanyProfile] = {}
        self.jobs: dict[str, JobPosting] = {}
        self.applications: dict[str, JobApplication] = {}
        self.offers: dict[str, EmploymentOffer] = {}

        # Services
        self.taxonomy = SkillTaxonomyService()
        self.candidate_workflow = CandidateWorkflowService()
        self.resume_extractor = ResumeTextExtractor(max_size_bytes=self.settings.max_resume_size_bytes)
        self.resume_quality = ResumeQualityAnalyzer()
        self.recommender = BidirectionalRecommender()
        self.jd_analyzer = JobDescriptionAnalyzer(self.taxonomy)
        self.job_lifecycle = JobLifecycleService()
        self.scheduler = InterviewSchedulerService()
        self.scorecards = ScorecardService()
        self.ics_generator = ICSInviteGenerator()
        self.ats_pipeline = ATSPipelineEngine()
        self.ats_automation = ATSAutomationEngine(self.ats_pipeline)
        self.sla_monitor = SLABottleneckMonitor()
        self.offer_manager = OfferManagerService()
        self.analytics = ExecutiveAnalyticsService()
        self.report_builder = ReportBuilderService()
        self.passwords = PasswordService(rounds=4 if self.settings.is_testing else self.settings.bcrypt_rounds)
        self.tokens = TokenService(
            secret_key=self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm,
            access_ttl_minutes=self.settings.access_token_ttl_minutes,
            refresh_ttl_days=self.settings.refresh_token_ttl_days,
        )
        self.rbac = RBACPolicyEngine()
        self.rate_limiter = TokenBucketRateLimiter(
            capacity=self.settings.rate_limit_requests_per_minute,
            refill_rate_per_second=self.settings.rate_limit_requests_per_minute / 60.0,
        )
        self.admin = EnterpriseAdminConsoleService()
        self.admin.diagnostics.register_probe("database", self.db.health_check)
