"""In-memory inverted full-text search index with field weighting and prefix matching."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass

from smarthire_enterprise.services.matching.tfidf_bm25 import tokenize


@dataclass(frozen=True, slots=True)
class SearchHit:
    """Ranked search result from InvertedSearchIndex."""

    doc_id: str
    score: float
    matched_terms: tuple[str, ...]


class InvertedSearchIndex:
    """Weighted inverted index supporting multi-field indexing, prefix search, and removal."""

    def __init__(self) -> None:
        self._postings: dict[str, dict[str, float]] = defaultdict(dict)  # term -> {doc_id: weight}
        self._doc_terms: dict[str, set[str]] = {}
        self._doc_lengths: dict[str, float] = {}

    def index_document(self, doc_id: str, fields: dict[str, tuple[str, float]]) -> None:
        """
        Index or re-index a document with weighted text fields.

        `fields` maps field_name -> (text_content, field_weight).
        """
        self.remove_document(doc_id)
        term_weights: Counter[str] = Counter()
        for text, weight in fields.values():
            for tok in tokenize(text):
                term_weights[tok] += weight

        if not term_weights:
            return
        self._doc_terms[doc_id] = set(term_weights.keys())
        self._doc_lengths[doc_id] = math.sqrt(sum(w * w for w in term_weights.values()))
        for term, w in term_weights.items():
            self._postings[term][doc_id] = w

    def remove_document(self, doc_id: str) -> None:
        """Remove a document from the inverted index."""
        terms = self._doc_terms.pop(doc_id, set())
        self._doc_lengths.pop(doc_id, None)
        for term in terms:
            posting = self._postings.get(term)
            if posting:
                posting.pop(doc_id, None)
                if not posting:
                    self._postings.pop(term, None)

    def search(self, query: str, *, top_k: int = 20, prefix_match: bool = True) -> list[SearchHit]:
        """Search indexed documents and return ranked SearchHit list."""
        q_tokens = tokenize(query)
        if not q_tokens or not self._doc_terms:
            return []

        n_docs = len(self._doc_terms)
        scores: dict[str, float] = defaultdict(float)
        matched: dict[str, set[str]] = defaultdict(set)

        for q in q_tokens:
            candidate_terms = [q] if q in self._postings else []
            if prefix_match:
                for term in self._postings:
                    if term != q and term.startswith(q):
                        candidate_terms.append(term)

            for term in candidate_terms:
                postings = self._postings.get(term, {})
                idf = math.log(1.0 + n_docs / max(1, len(postings)))
                boost = 1.0 if term == q else 0.7
                for doc_id, tf_weight in postings.items():
                    scores[doc_id] += tf_weight * idf * boost
                    matched[doc_id].add(term)

        hits: list[SearchHit] = []
        for doc_id, raw_score in scores.items():
            norm = self._doc_lengths.get(doc_id, 1.0) or 1.0
            hits.append(
                SearchHit(
                    doc_id=doc_id,
                    score=round(raw_score / norm, 4),
                    matched_terms=tuple(sorted(matched[doc_id])),
                )
            )
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]
