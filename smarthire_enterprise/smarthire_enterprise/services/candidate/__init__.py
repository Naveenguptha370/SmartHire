"""Candidate management, skill taxonomy, timeline, and workflow services."""

from smarthire_enterprise.services.candidate.deduplication import (
    CandidateDeduplicationService,
    DuplicateMatch,
)
from smarthire_enterprise.services.candidate.skill_taxonomy import (
    SkillDefinition,
    SkillTaxonomyService,
)
from smarthire_enterprise.services.candidate.talent_pool import (
    CandidateSearchCriteria,
    SavedCandidateSearch,
    TalentPool,
    TalentPoolService,
)
from smarthire_enterprise.services.candidate.timeline import (
    CandidateTimelineService,
    CareerProgression,
    TimelineGap,
)

__all__ = [
    "SkillDefinition",
    "SkillTaxonomyService",
    "CandidateTimelineService",
    "CareerProgression",
    "TimelineGap",
    "CandidateDeduplicationService",
    "DuplicateMatch",
    "TalentPool",
    "CandidateSearchCriteria",
    "SavedCandidateSearch",
    "TalentPoolService",
]
