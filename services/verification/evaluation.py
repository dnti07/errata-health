"""Reproducible evaluation of the synthetic cases. The answer key enters here."""

from __future__ import annotations

from .legacy import cases
from .retrieval import bm25, overlap, tfidf
from .review import inspect_case


def records(bank: dict) -> list[dict]:
    rows = []
    for identifier, case in bank.items():
        docs = [text for _, text in case["turns"]]
        inspected = inspect_case(case)
        for claim, hint in zip(case["claims"], inspected["claims"], strict=True):
            text = hint["text"]
            target = claim["ref"]
            tf = tfidf(text, docs)
            ov = overlap(text, docs)
            bm = bm25(text, docs)
            rows.append(
                {
                    "case": identifier,
                    "claim": hint["id"],
                    "gold": claim["label"],
                    "target": target,
                    "tfidf": tf[0][0] if tf else 0,
                    "overlap": ov[0][0] if ov else 0,
                    "bm25": bm[0][0] if bm else 0,
                    "top_two": [i for i, _ in tf[:2]],
                    "context": hint["sources"],
                    "state": hint["state"],
                }
            )
    return rows


def benchmark() -> dict:
    """Small aggregate counts for the governance view."""
    rows = records(cases())
    errors = [r for r in rows if r["gold"] != "keep"]

    def hits(name: str) -> int:
        return sum(r[name] == r["target"] for r in rows)

    return {
        "n": len(rows),
        "top1": hits("tfidf"),
        "overlap": hits("overlap"),
        "bm25": hits("bm25"),
        "flawed": len(errors),
        "flawed_hits": sum(r["tfidf"] == r["target"] for r in errors),
        "context_hits": sum(r["target"] in r["context"] for r in rows),
        "context_lines": sum(len(r["context"]) for r in rows),
        "contextual_cues": sum(len(r["context"]) > 1 for r in rows),
    }
