"""Unit tests for BM25Scorer, TfIdfCosineScorer, and HybridTextSimilarityEngine."""

from __future__ import annotations

from smarthire_enterprise.services.matching.tfidf_bm25 import (
    BM25Scorer,
    HybridTextSimilarityEngine,
    TfIdfCosineScorer,
)


def test_bm25_and_tfidf_ranking() -> None:
    query = "Senior Python FastAPI PostgreSQL Kubernetes backend engineer"
    docs = [
        "Python developer experienced with FastAPI, PostgreSQL, Docker, and Kubernetes microservices.",
        "Graphic designer specializing in Adobe Illustrator, Figma, and brand typography.",
        "Backend engineer using Python and SQLite for REST APIs.",
    ]

    bm25 = BM25Scorer(docs).score_all_normalized(query)
    assert bm25[0] > bm25[2] > bm25[1]

    tfidf = TfIdfCosineScorer().rank_documents(query, docs)
    assert tfidf[0] > tfidf[2] > tfidf[1]

    hybrid = HybridTextSimilarityEngine().rank(query, docs)
    assert hybrid[0] > hybrid[2] > hybrid[1]
    assert 0.0 <= hybrid[1] <= 1.0
