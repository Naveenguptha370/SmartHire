"""Unit tests for InvertedSearchIndex."""

from __future__ import annotations

from smarthire_enterprise.db.search_index import InvertedSearchIndex


def test_inverted_search_index_weighting_prefix_and_removal() -> None:
    idx = InvertedSearchIndex()
    idx.index_document(
        "job_1",
        {"title": ("Senior Python Backend Engineer", 3.0), "skills": ("FastAPI PostgreSQL", 2.0)},
    )
    idx.index_document(
        "job_2",
        {"title": ("Frontend Designer", 3.0), "description": ("Python scripting helpful", 1.0)},
    )

    hits = idx.search("pyth fastapi")
    assert len(hits) == 2
    assert hits[0].doc_id == "job_1"

    idx.remove_document("job_1")
    hits_after = idx.search("fastapi")
    assert hits_after == []
