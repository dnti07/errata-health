"""Auditable retrieval. Only the text of a claim and the indexed turns enter here."""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from typing import Protocol

from .legacy import rank, terms

Ranking = list[tuple[int, float]]
BM25_K1 = 1.2
BM25_B = 0.75


class Retriever(Protocol):
    """Contract for a future locally validated ranker, such as dense embeddings.

    Return one-based turn positions with positive ranking scores, descending.
    Scores have no probabilistic interpretation. An empty list means abstain.
    """

    def __call__(self, query: str, documents: Sequence[str]) -> Ranking: ...


def _positive(scores: Sequence[float]) -> Ranking:
    return sorted(
        [(i, s) for i, s in enumerate(scores, 1) if s > 0],
        key=lambda pair: (-pair[1], pair[0]),
    )


def overlap(query: str, documents: Sequence[str]) -> Ranking:
    words = set(terms(query))
    return _positive([len(words.intersection(terms(doc))) for doc in documents])


def tfidf(query: str, documents: Sequence[str]) -> Ranking:
    return [(i, score) for i, score in rank(query, documents) if score > 0]


def bm25(query: str, documents: Sequence[str]) -> Ranking:
    """Okapi BM25 with positive IDF, distinct query terms, and local turn lengths."""
    bag = [Counter(terms(doc)) for doc in documents]
    n = len(bag)
    if not n:
        return []
    avg = sum(row.total() for row in bag) / n
    if avg == 0:
        return []
    df = Counter(t for row in bag for t in row)
    weights = {
        t: math.log1p((n - df[t] + 0.5) / (df[t] + 0.5))
        for t in dict.fromkeys(terms(query))
        if df[t]
    }

    def score(row: Counter[str]) -> float:
        scale = BM25_K1 * (1 - BM25_B + BM25_B * row.total() / avg)
        return sum(
            weight * (BM25_K1 + 1) * row[t] / (row[t] + scale)
            for t, weight in weights.items()
        )

    return _positive([score(row) for row in bag])


def checked_retrieval(
    rank_fn: Retriever, query: str, turns: Sequence[str]
) -> list[int]:
    """Fail closed on a malformed future adapter response."""
    seen: list[int] = []
    previous = math.inf
    for index, value in rank_fn(query, turns):
        if (
            type(index) is not int
            or not 1 <= index <= len(turns)
            or index in seen
            or type(value) not in {float, int}
            or not math.isfinite(value)
            or not 0 < value <= previous
        ):
            raise ValueError("Invalid ranking from retrieval adapter")
        previous = value
        seen.append(index)
    return seen
