"""Okapi BM25 and TF-IDF cosine similarity engines for local intelligent matching."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "as", "is", "are", "was", "were", "be",
        "been", "being", "have", "has", "had", "do", "does", "did", "will",
        "would", "could", "should", "may", "might", "must", "can", "this",
        "that", "these", "those", "i", "we", "you", "they", "it", "our", "your",
    }
)


def tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric/tech-token tokenizer removing common stopwords."""
    raw_tokens = re.findall(r"[a-z0-9][a-z0-9+#.-]*", text.lower())
    return [t for t in raw_tokens if len(t) > 1 and t not in STOPWORDS]


class BM25Scorer:
    """Okapi BM25 ranker over a corpus of candidate or job documents."""

    def __init__(self, corpus: Sequence[str], *, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._docs: list[list[str]] = [tokenize(doc) for doc in corpus]
        self._doc_freqs: list[Counter[str]] = [Counter(d) for d in self._docs]
        self._n_docs = len(self._docs)
        self._avg_dl = (sum(len(d) for d in self._docs) / self._n_docs) if self._n_docs else 0.0
        self._idf: dict[str, float] = {}
        self._build_idf()

    def _build_idf(self) -> None:
        df: Counter[str] = Counter()
        for doc_counter in self._doc_freqs:
            for term in doc_counter:
                df[term] += 1
        for term, freq in df.items():
            self._idf[term] = math.log(1.0 + (self._n_docs - freq + 0.5) / (freq + 0.5))

    def score(self, query: str, doc_index: int) -> float:
        """Compute raw BM25 relevance score for a single document."""
        if not self._docs or not (0 <= doc_index < self._n_docs):
            return 0.0
        q_tokens = tokenize(query)
        if not q_tokens:
            return 0.0
        doc_len = len(self._docs[doc_index])
        if doc_len == 0 or self._avg_dl == 0:
            return 0.0
        tf_map = self._doc_freqs[doc_index]
        total = 0.0
        for term in q_tokens:
            if term not in tf_map:
                continue
            tf = tf_map[term]
            idf = self._idf.get(term, 0.0)
            denom = tf + self.k1 * (1.0 - self.b + self.b * (doc_len / self._avg_dl))
            total += idf * ((tf * (self.k1 + 1.0)) / denom)
        return total

    def score_all_normalized(self, query: str) -> list[float]:
        """Score all documents and normalize into [0.0, 1.0]."""
        raw = [self.score(query, idx) for idx in range(self._n_docs)]
        peak = max(raw, default=0.0)
        if peak <= 0.0:
            return [0.0] * self._n_docs
        return [round(s / peak, 4) for s in raw]


class TfIdfCosineScorer:
    """TF-IDF cosine similarity scorer powered by scikit-learn."""

    def __init__(self, ngram_range: tuple[int, int] = (1, 2)) -> None:
        self._ngram_range = ngram_range

    def similarity(self, text_a: str, text_b: str) -> float:
        """Compute pairwise cosine similarity in [0.0, 1.0] between two texts."""
        if not text_a.strip() or not text_b.strip():
            return 0.0
        vec = TfidfVectorizer(stop_words="english", ngram_range=self._ngram_range)
        try:
            matrix = vec.fit_transform([text_a, text_b])
        except ValueError:
            return 0.0
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        return round(max(0.0, min(1.0, sim)), 4)

    def rank_documents(self, query: str, documents: Sequence[str]) -> list[float]:
        """Return cosine similarity scores in [0.0, 1.0] for each document against query."""
        if not query.strip() or not documents:
            return [0.0] * len(documents)
        vec = TfidfVectorizer(stop_words="english", ngram_range=self._ngram_range)
        try:
            matrix = vec.fit_transform([query, *documents])
        except ValueError:
            return [0.0] * len(documents)
        sims = cosine_similarity(matrix[0:1], matrix[1:])[0]
        return [round(max(0.0, min(1.0, float(s))), 4) for s in sims]


class HybridTextSimilarityEngine:
    """Combines normalized BM25 and TF-IDF cosine similarity for robust text matching."""

    def __init__(self, bm25_weight: float = 0.45, tfidf_weight: float = 0.55) -> None:
        total = bm25_weight + tfidf_weight
        self.bm25_weight = bm25_weight / total
        self.tfidf_weight = tfidf_weight / total
        self._tfidf = TfIdfCosineScorer()

    def rank(self, query: str, documents: Sequence[str]) -> list[float]:
        """Return blended similarity scores in [0.0, 1.0] for each document."""
        if not documents or not query.strip():
            return [0.0] * len(documents)
        bm25_scores = BM25Scorer(documents).score_all_normalized(query)
        tfidf_scores = self._tfidf.rank_documents(query, documents)
        return [
            round(self.bm25_weight * b + self.tfidf_weight * t, 4)
            for b, t in zip(bm25_scores, tfidf_scores)
        ]
