"""End-to-end recruitment lifecycle test spanning all 10 SmartHire Enterprise phases."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from smarthire_enterprise.core.config import Settings
from smarthire_enterprise.db.engine import DatabaseEngine
from smarthire_enterprise.models.ats import (
    EmploymentOffer,
    ScreeningAnswer,
    ScreeningQuestion,
)
from smarthire_enterprise.models.candidate import CandidateProfile, CandidateSkill
from smarthire_enterprise.models.enums import (
    ApplicationStage,
    AuditAction,
    InterviewMode,
    OfferStatus,
    TenantPlan,
    UserRole,
)
from smarthire_enterprise.models.interview import CriterionScore, InterviewScorecard, RubricCriterion
from smarthire_enterprise.models.job import JobPosting, JobRequisition, JobSkillRequirement
from smarthire_enterprise.models.user import UserAccount
from smarthire_enterprise.services.analytics.executive_summary import ExecutiveAnalyticsService
from smarthire_enterprise.services.analytics.report_builder import ReportBuilderService
from smarthire_enterprise.services.assessments.evaluator import AssessmentEvaluatorService
from smarthire_enterprise.services.assessments.question_bank import QuestionBankService
from smarthire_enterprise.services.ats.automation_rules import ATSAutomationEngine, AutomationRule
from smarthire_enterprise.services.ats.offer_manager import OfferManagerService
from smarthire_enterprise.services.ats.pipeline_engine import ATSPipelineEngine
from smarthire_enterprise.services.ats.screening import ScreeningQuestionnaireService
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService
from smarthire_enterprise.services.candidate.workflow import CandidateWorkflowService
from smarthire_enterprise.services.compliance.soc2_controls import SOC2ComplianceService
from smarthire_enterprise.services.enterprise.admin_console import EnterpriseAdminConsoleService
from smarthire_enterprise.services.interviews.calendar_ics import ICSInviteGenerator
from smarthire_enterprise.services.interviews.rubrics import RubricService
from smarthire_enterprise.services.interviews.scheduler import InterviewSchedulerService
from smarthire_enterprise.services.interviews.scorecards import ScorecardService
from smarthire_enterprise.services.jobs.jd_analyzer import JobDescriptionAnalyzer
from smarthire_enterprise.services.jobs.lifecycle import JobLifecycleService
from smarthire_enterprise.services.jobs.requisition import RequisitionService
from smarthire_enterprise.services.matching.recommender import BidirectionalRecommender
from smarthire_enterprise.services.matching.scorer import JobRequirementSpec
from smarthire_enterprise.services.onboarding.background_check import BackgroundCheckService
from smarthire_enterprise.services.onboarding.checklist import OnboardingChecklistService
from smarthire_enterprise.services.parsing.quality_analyzer import ResumeQualityAnalyzer
from smarthire_enterprise.services.security.privacy_gdpr import PrivacyGDPRService


def test_full_enterprise_recruitment_lifecycle() -> None:
    now = datetime(2026, 7, 1, 12, 0, tzinfo=timezone.utc)
    settings = Settings(environment="testing", database_url="sqlite:///:memory:")
    db = DatabaseEngine(settings.database_url)
    db.create_schema()

    # Phase 8: Tenant & Admin Console
    admin = EnterpriseAdminConsoleService()
    admin.diagnostics.register_probe("db", db.health_check)
    tenant = admin.tenants.create_tenant("TechNova", "technova", plan=TenantPlan.ENTERPRISE)
    admin.quotas.consume(tenant.id, tenant.plan, "max_active_jobs", 1)

    # Phase 1 & 2: Candidate + Resume Intelligence
    taxonomy = SkillTaxonomyService()
    resume_text = (
        "Alex Mercer\nalex@dev.io | 555-123-4567\n"
        "Summary\nSenior Python Engineer with 6+ years of experience.\n"
        "Skills\nPython, FastAPI, PostgreSQL, Docker, Kubernetes\n"
        "Experience\n- Architected FastAPI services and reduced latency by 40%\n"
        "Education\nB.S. Computer Science (2015 - 2019)\n"
    )
    quality = ResumeQualityAnalyzer().analyze(resume_text)
    assert quality.overall_score >= 60

    cand_user = UserAccount(email="alex@dev.io", full_name="Alex Mercer", role=UserRole.CANDIDATE, tenant_id=tenant.id)
    cand = CandidateProfile(
        user_id=cand_user.id,
        full_name="Alex Mercer",
        email="alex@dev.io",
        headline="Senior Python Engineer",
        bio="Building scalable FastAPI and PostgreSQL systems for 6 years.",
        location="Austin, TX",
        experience_years=6.0,
        open_to_remote=True,
        skills=[CandidateSkill(name=taxonomy.display_name(s), canonical_name=s) for s in ("python", "fastapi", "postgresql")],
        tenant_id=tenant.id,
    )
    wf = CandidateWorkflowService()
    assert wf.compute_completeness(cand).score >= 40

    # Phase 3: Requisition, JD Analysis, Publishing
    req_svc = RequisitionService()
    req = req_svc.create(
        JobRequisition(
            company_id="cmp_1", department="Engineering", title="Staff Python Engineer",
            headcount=1, hiring_manager_id="hm_1", approver_ids=["hm_1"], tenant_id=tenant.id,
        )
    )
    req_svc.submit_for_approval(req.id)
    req_svc.approve(req.id, "hm_1")

    jd_analysis = JobDescriptionAnalyzer(taxonomy).analyze(
        "Staff Python Engineer",
        "Build scalable Python, FastAPI, and PostgreSQL microservices with automated pytest suites.",
    )
    assert jd_analysis.inclusivity_score == 100

    job = JobPosting(
        requisition_id=req.id, company_id="cmp_1", recruiter_id="rec_1",
        title="Staff Python Engineer",
        description="Build scalable Python, FastAPI, and PostgreSQL microservices.",
        location="Remote", is_remote=True,
        skills=[JobSkillRequirement(skill_name=s) for s in ("Python", "FastAPI", "PostgreSQL")],
        tenant_id=tenant.id,
    )
    JobLifecycleService().publish(job, now=now)

    # Phase 2: Matching
    recs = BidirectionalRecommender().recommend_candidates_for_job(
        JobRequirementSpec(
            job_id=job.id, title=job.title, description=job.description,
            required_skills=("Python", "FastAPI", "PostgreSQL"), is_remote=True,
        ),
        [cand],
    )
    assert recs[0].score.overall_score >= 85.0

    # Phase 5: ATS Application, Screening, Automation
    pipe = ATSPipelineEngine()
    auto = ATSAutomationEngine(pipe)
    auto.add_rule(
        AutomationRule(
            name="Fast-Track", trigger_stage=ApplicationStage.APPLIED,
            min_match_score=80.0, target_stage=ApplicationStage.SCREENING,
        )
    )
    app = pipe.submit_application(job_id=job.id, candidate_id=cand.id, match_score=recs[0].score.overall_score, tenant_id=tenant.id)
    q = ScreeningQuestion(prompt="Authorized?", is_knockout=True, expected_answer="yes")
    ScreeningQuestionnaireService().apply_to_application(app, [q], [ScreeningAnswer(question_id=q.id, answer_value="yes")])
    auto.evaluate(app)
    assert app.stage == ApplicationStage.SCREENING

    # Technical Assessment
    questions = QuestionBankService().build_assessment_set(("python",), max_questions=2)
    asmt_eval = AssessmentEvaluatorService()
    asmt_sess = asmt_eval.create_session(candidate_id=cand.id, job_id=job.id, questions=questions)
    asmt_eval.start_session(asmt_sess.id, now=now)
    ans = {qn.id: qn.correct_option for qn in questions if qn.question_type == "mcq"}
    asmt_res = asmt_eval.submit_and_grade(asmt_sess.id, ans, now=now + timedelta(minutes=10))
    assert asmt_res.passed is True

    # Phase 4: Interview, .ics, Rubric, Scorecard
    scheduler = InterviewSchedulerService()
    iv_sess = scheduler.schedule_interview(
        application_id=app.id, job_id=job.id, candidate_id=cand.id,
        interviewer_ids=["iv_1"], start_utc=now + timedelta(days=1),
        end_utc=now + timedelta(days=1, minutes=45), mode=InterviewMode.VIDEO, tenant_id=tenant.id,
    )
    assert "BEGIN:VCALENDAR" in ICSInviteGenerator().generate_invite(iv_sess)

    rubric_svc = RubricService()
    crit = RubricCriterion(name="Architecture", weight=1.0, max_score=5)
    rubric = rubric_svc.create_rubric("Backend", criteria=[crit])
    assert rubric_svc.evaluate_scores(rubric.id, [CriterionScore(criterion_id=crit.id, criterion_name="Architecture", score=5)]).weighted_percentage == 100.0

    sc_svc = ScorecardService()
    sc_svc.submit_scorecard(InterviewScorecard(interview_id=iv_sess.id, application_id=app.id, interviewer_id="iv_1", rubric_id=rubric.id, recommendation="STRONG_HIRE"))
    assert sc_svc.compute_consensus(app.id).consensus_decision == "STRONG_HIRE"

    # Offer + Hire + Onboarding
    offer_svc = OfferManagerService()
    offer = offer_svc.create_offer(
        EmploymentOffer(
            application_id=app.id, job_id=job.id, candidate_id=cand.id,
            base_salary=170000, start_date_iso="2026-08-01", expires_at=now + timedelta(days=7),
            tenant_id=tenant.id,
        )
    )
    offer_svc.submit_for_approval(offer.id)
    offer_svc.accept_offer(offer.id, now=now + timedelta(hours=2))
    assert offer.status == OfferStatus.ACCEPTED

    pipe.transition_stage(app.id, ApplicationStage.HIRED, "rec_1")
    req_svc.record_hire(req.id, 1)

    bgc = BackgroundCheckService()
    case = bgc.initiate_case(candidate_id=cand.id, offer_id=offer.id, check_types=("employment",))
    bgc.record_consent(case.id)
    bgc.update_item(case.id, "employment", "CLEARED")
    assert case.overall_status == "CLEARED"

    ob_plan = OnboardingChecklistService().create_plan(candidate_id=cand.id, department="Engineering", start_date_iso="2026-08-01")
    assert len(ob_plan.tasks) >= 5

    # Phase 6, 7 & 10: Analytics, SOC2 Compliance, Audit, GDPR
    snap = ExecutiveAnalyticsService().build_snapshot(period_label="2026-Q3", jobs=[job], applications=[app], offers=[offer])
    assert snap.funnel.hired_count == 1
    assert "| HIRED | 1 |" in ReportBuilderService.funnel_to_markdown(snap.funnel)

    admin.audit.record(actor_id="rec_1", action=AuditAction.CREATE, entity_type="offer", entity_id=offer.id, tenant_id=tenant.id)
    soc2 = SOC2ComplianceService().evaluate(settings, admin.audit)
    assert soc2.compliance_score_pct == 100.0

    PrivacyGDPRService.anonymize_for_erasure(cand_user, cand)
    assert cand.is_deleted is True
