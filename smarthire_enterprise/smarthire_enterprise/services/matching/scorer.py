"""Multi-factor candidate-to-job compatibility scoring engine."""

from __future__ import annotations

from dataclasses import dataclass, field

from smarthire_enterprise.models.candidate import CandidateProfile
from smarthire_enterprise.models.enums import EmploymentType
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService
from smarthire_enterprise.services.matching.tfidf_bm25 import HybridTextSimilarityEngine


@dataclass(frozen=True, slots=True)
class JobRequirementSpec:
    """Normalized job specification for candidate matching."""

    job_id: str
    title: str
    description: str
    required_skills: tuple[str, ...] = ()
    preferred_skills: tuple[str, ...] = ()
    min_experience_years: float = 0.0
    max_experience_years: float | None = None
    location: str = ""
    is_remote: bool = False
    salary_min: int | None = None
    salary_max: int | None = None
    employment_type: EmploymentType = EmploymentType.FULL_TIME


@dataclass(frozen=True, slots=True)
class MatchWeights:
    """Configurable weights summing to 1.0 for compatibility scoring."""

    skills: float = 0.45
    experience: float = 0.20
    text_similarity: float = 0.15
    location: float = 0.10
    compensation: float = 0.10

    def normalized(self) -> MatchWeights:
        total = self.skills + self.experience + self.text_similarity + self.location + self.compensation
        if total <= 0:
            return MatchWeights()
        return MatchWeights(
            skills=self.skills / total,
            experience=self.experience / total,
            text_similarity=self.text_similarity / total,
            location=self.location / total,
            compensation=self.compensation / total,
        )


@dataclass(frozen=True, slots=True)
class CompatibilityScore:
    """Detailed 0-100 compatibility score breakdown."""

    candidate_id: str
    job_id: str
    overall_score: float
    skill_score: float
    experience_score: float
    text_score: float
    location_score: float
    compensation_score: float
    matched_required_skills: tuple[str, ...] = ()
    matched_preferred_skills: tuple[str, ...] = ()
    missing_required_skills: tuple[str, ...] = ()
    partial_skill_matches: dict[str, str] = field(default_factory=dict)


class CandidateJobScorer:
    """Computes transparent multi-factor compatibility scores between candidates and jobs."""

    def __init__(
        self,
        taxonomy: SkillTaxonomyService | None = None,
        text_engine: HybridTextSimilarityEngine | None = None,
        weights: MatchWeights | None = None,
    ) -> None:
        self._taxonomy = taxonomy or SkillTaxonomyService()
        self._text_engine = text_engine or HybridTextSimilarityEngine()
        self._weights = (weights or MatchWeights()).normalized()

    def score(self, candidate: CandidateProfile, job: JobRequirementSpec) -> CompatibilityScore:
        """Compute full compatibility breakdown for a candidate-job pair."""
        skill_score, matched_req, matched_pref, missing_req, partial = self._score_skills(candidate, job)
        exp_score = self._score_experience(candidate.experience_years, job)
        loc_score = self._score_location(candidate, job)
        comp_score = self._score_compensation(candidate.expected_salary, job)

        cand_doc = self._candidate_text(candidate)
        job_doc = f"{job.title} {job.description} {' '.join(job.required_skills)} {' '.join(job.preferred_skills)}"
        text_sim = self._text_engine.rank(job_doc, [cand_doc])[0]
        text_score = round(text_sim * 100.0, 2)

        overall = (
            self._weights.skills * skill_score
            + self._weights.experience * exp_score
            + self._weights.text_similarity * text_score
            + self._weights.location * loc_score
            + self._weights.compensation * comp_score
        )
        return CompatibilityScore(
            candidate_id=candidate.id,
            job_id=job.job_id,
            overall_score=round(min(100.0, max(0.0, overall)), 2),
            skill_score=round(skill_score, 2),
            experience_score=round(exp_score, 2),
            text_score=text_score,
            location_score=round(loc_score, 2),
            compensation_score=round(comp_score, 2),
            matched_required_skills=tuple(matched_req),
            matched_preferred_skills=tuple(matched_pref),
            missing_required_skills=tuple(missing_req),
            partial_skill_matches=partial,
        )

    def _score_skills(
        self,
        candidate: CandidateProfile,
        job: JobRequirementSpec,
    ) -> tuple[float, list[str], list[str], list[str], dict[str, str]]:
        cand_skills = {self._taxonomy.normalize(s.name) for s in candidate.skills}
        req_norm = [self._taxonomy.normalize(s) for s in job.required_skills]
        pref_norm = [self._taxonomy.normalize(s) for s in job.preferred_skills]

        matched_req: list[str] = []
        missing_req: list[str] = []
        partial: dict[str, str] = {}
        req_points = 0.0

        for req in req_norm:
            if req in cand_skills:
                matched_req.append(req)
                req_points += 1.0
            else:
                best_sim = 0.0
                best_cand = ""
                for cs in cand_skills:
                    sim = self._taxonomy.compute_taxonomy_similarity(req, cs)
                    if sim > best_sim:
                        best_sim = sim
                        best_cand = cs
                if best_sim >= 0.45:
                    req_points += best_sim * 0.75
                    partial[req] = best_cand
                missing_req.append(req)

        matched_pref = [p for p in pref_norm if p in cand_skills]

        if not req_norm and not pref_norm:
            return 100.0, matched_req, matched_pref, missing_req, partial

        req_ratio = (req_points / len(req_norm)) if req_norm else 1.0
        pref_ratio = (len(matched_pref) / len(pref_norm)) if pref_norm else 1.0
        if req_norm and pref_norm:
            score = (0.8 * req_ratio + 0.2 * pref_ratio) * 100.0
        elif req_norm:
            score = req_ratio * 100.0
        else:
            score = pref_ratio * 100.0
        return score, matched_req, matched_pref, missing_req, partial

    @staticmethod
    def _score_experience(cand_years: float, job: JobRequirementSpec) -> float:
        if job.min_experience_years <= 0:
            return 100.0
        if cand_years >= job.min_experience_years:
            if job.max_experience_years and cand_years > job.max_experience_years + 5:
                return 85.0
            return 100.0
        ratio = max(0.0, cand_years / job.min_experience_years)
        return round(ratio * 100.0, 2)

    @staticmethod
    def _score_location(candidate: CandidateProfile, job: JobRequirementSpec) -> float:
        if job.is_remote and candidate.open_to_remote:
            return 100.0
        if not job.location or not candidate.location:
            return 75.0
        if job.location.strip().lower() in candidate.location.lower() or candidate.location.strip().lower() in job.location.lower():
            return 100.0
        if candidate.willing_to_relocate:
            return 70.0
        return 30.0

    @staticmethod
    def _score_compensation(expected_salary: int | None, job: JobRequirementSpec) -> float:
        if expected_salary is None or (job.salary_min is None and job.salary_max is None):
            return 85.0
        if job.salary_max is not None and expected_salary <= job.salary_max:
            return 100.0
        if job.salary_max is not None and expected_salary > job.salary_max:
            over_ratio = (expected_salary - job.salary_max) / max(1, job.salary_max)
            return max(0.0, round(100.0 - over_ratio * 200.0, 2))
        return 85.0

    @staticmethod
    def _candidate_text(candidate: CandidateProfile) -> str:
        skills_str = " ".join(s.name for s in candidate.skills)
        exp_str = " ".join(f"{e.title} {e.description}" for e in candidate.experiences)
        return f"{candidate.headline} {candidate.bio} {skills_str} {exp_str}".strip()
