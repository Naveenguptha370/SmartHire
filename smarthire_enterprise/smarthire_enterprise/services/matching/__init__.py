"""Intelligent candidate-to-job matching, TF-IDF/BM25 ranking, and explainability."""

from smarthire_enterprise.services.matching.explainer import (
    MatchExplanation,
    MatchExplainerService,
    SkillGapItem,
)
from smarthire_enterprise.services.matching.recommender import (
    BidirectionalRecommender,
    RankedRecommendation,
)
from smarthire_enterprise.services.matching.scorer import (
    CandidateJobScorer,
    CompatibilityScore,
    JobRequirementSpec,
    MatchWeights,
)
from smarthire_enterprise.services.matching.tfidf_bm25 import (
    BM25Scorer,
    HybridTextSimilarityEngine,
    TfIdfCosineScorer,
)

__all__ = [
    "BM25Scorer",
    "TfIdfCosineScorer",
    "HybridTextSimilarityEngine",
    "CandidateJobScorer",
    "CompatibilityScore",
    "JobRequirementSpec",
    "MatchWeights",
    "MatchExplanation",
    "MatchExplainerService",
    "SkillGapItem",
    "BidirectionalRecommender",
    "RankedRecommendation",
]
