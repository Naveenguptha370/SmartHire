"""Talent pool segmentation, saved candidate searches, and referral tracking."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from smarthire_enterprise.core.exceptions import ConflictError, NotFoundError
from smarthire_enterprise.models.base import generate_id
from smarthire_enterprise.models.candidate import CandidateProfile, CandidateReferral
from smarthire_enterprise.models.enums import AvailabilityStatus
from smarthire_enterprise.services.candidate.skill_taxonomy import SkillTaxonomyService


@dataclass
class TalentPool:
    """Named collection of curated candidates for proactive sourcing."""

    name: str
    owner_id: str
    description: str = ""
    id: str = field(default_factory=lambda: generate_id("tpl"))
    candidate_ids: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    is_shared: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True)
class CandidateSearchCriteria:
    """Structured filter criteria for searching candidate talent pools."""

    required_skills: tuple[str, ...] = ()
    min_experience_years: float = 0.0
    max_expected_salary: int | None = None
    availabilities: tuple[AvailabilityStatus, ...] = ()
    location_contains: str = ""
    remote_only: bool = False
    tags: tuple[str, ...] = ()


@dataclass
class SavedCandidateSearch:
    """Persisted recruiter search query."""

    name: str
    owner_id: str
    criteria: CandidateSearchCriteria
    id: str = field(default_factory=lambda: generate_id("scs"))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class TalentPoolService:
    """Manages talent pools, saved searches, and employee referrals."""

    def __init__(self, taxonomy: SkillTaxonomyService | None = None) -> None:
        self._taxonomy = taxonomy or SkillTaxonomyService()
        self._pools: dict[str, TalentPool] = {}
        self._saved_searches: dict[str, SavedCandidateSearch] = {}
        self._referrals: dict[str, CandidateReferral] = {}

    def create_pool(
        self,
        name: str,
        owner_id: str,
        *,
        description: str = "",
        tags: list[str] | None = None,
        is_shared: bool = True,
    ) -> TalentPool:
        """Create a new talent pool."""
        for existing in self._pools.values():
            if existing.name.lower() == name.strip().lower() and existing.owner_id == owner_id:
                raise ConflictError(f"Talent pool '{name}' already exists for owner")
        pool = TalentPool(
            name=name.strip(),
            owner_id=owner_id,
            description=description,
            tags=tags or [],
            is_shared=is_shared,
        )
        self._pools[pool.id] = pool
        return pool

    def get_pool(self, pool_id: str) -> TalentPool:
        """Retrieve a talent pool or raise NotFoundError."""
        if pool_id not in self._pools:
            raise NotFoundError(f"TalentPool {pool_id} not found")
        return self._pools[pool_id]

    def add_candidate(self, pool_id: str, candidate_id: str) -> TalentPool:
        """Add a candidate ID to a talent pool idempotently."""
        pool = self.get_pool(pool_id)
        if candidate_id not in pool.candidate_ids:
            pool.candidate_ids.append(candidate_id)
        return pool

    def remove_candidate(self, pool_id: str, candidate_id: str) -> TalentPool:
        """Remove a candidate ID from a talent pool."""
        pool = self.get_pool(pool_id)
        if candidate_id in pool.candidate_ids:
            pool.candidate_ids.remove(candidate_id)
        return pool

    def search_candidates(
        self,
        candidates: list[CandidateProfile],
        criteria: CandidateSearchCriteria,
    ) -> list[CandidateProfile]:
        """Filter candidates matching all specified search criteria."""
        req_skills = {self._taxonomy.normalize(s) for s in criteria.required_skills}
        req_tags = {t.strip().lower() for t in criteria.tags}
        loc_needle = criteria.location_contains.strip().lower()

        results: list[CandidateProfile] = []
        for cand in candidates:
            if cand.is_deleted:
                continue
            if cand.experience_years < criteria.min_experience_years:
                continue
            if (
                criteria.max_expected_salary is not None
                and cand.expected_salary is not None
                and cand.expected_salary > criteria.max_expected_salary
            ):
                continue
            if criteria.availabilities and cand.availability not in criteria.availabilities:
                continue
            if criteria.remote_only and not cand.open_to_remote:
                continue
            if loc_needle and loc_needle not in cand.location.lower():
                continue
            if req_skills:
                cand_skills = {self._taxonomy.normalize(s.name) for s in cand.skills}
                if not req_skills.issubset(cand_skills):
                    continue
            if req_tags:
                cand_tags = {t.strip().lower() for t in cand.tags}
                if not req_tags.issubset(cand_tags):
                    continue
            results.append(cand)
        return results

    def save_search(
        self,
        name: str,
        owner_id: str,
        criteria: CandidateSearchCriteria,
    ) -> SavedCandidateSearch:
        """Persist a reusable search query."""
        saved = SavedCandidateSearch(name=name.strip(), owner_id=owner_id, criteria=criteria)
        self._saved_searches[saved.id] = saved
        return saved

    def run_saved_search(
        self,
        search_id: str,
        candidates: list[CandidateProfile],
    ) -> list[CandidateProfile]:
        """Execute a previously saved search."""
        if search_id not in self._saved_searches:
            raise NotFoundError(f"SavedCandidateSearch {search_id} not found")
        return self.search_candidates(candidates, self._saved_searches[search_id].criteria)

    def register_referral(
        self,
        candidate_id: str,
        referrer_user_id: str,
        *,
        job_id: str | None = None,
        relationship: str = "colleague",
        endorsement_note: str = "",
    ) -> CandidateReferral:
        """Register an employee referral for a candidate, preventing duplicate referrals."""
        for existing in self._referrals.values():
            if existing.candidate_id == candidate_id and existing.job_id == job_id:
                raise ConflictError("Candidate has already been referred for this job")
        referral = CandidateReferral(
            candidate_id=candidate_id,
            referrer_user_id=referrer_user_id,
            job_id=job_id,
            relationship=relationship,
            endorsement_note=endorsement_note,
        )
        self._referrals[referral.id] = referral
        return referral

    def list_referrals_for_candidate(self, candidate_id: str) -> list[CandidateReferral]:
        """Return all referral records for a candidate."""
        return [r for r in self._referrals.values() if r.candidate_id == candidate_id]
