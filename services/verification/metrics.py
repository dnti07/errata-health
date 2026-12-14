"""Deterministic development-set metrics and clustered resampling.

A single reference turn is available per claim. Exact reference agreement
cannot establish whether the reference or the claim is clinically correct.
"""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from .evaluation import records
from .legacy import cases
from .retrieval import BM25_B, BM25_K1
from .review import MAX_LINKS, UNCERTAIN

SEED = 105340
REPEATS = 2000
EXPECTED = {
    "Supported": "keep",
    "Contradicted": "conflict",
    "Changed fact": "conflict",
    "Added detail": "added",
    "Dropped condition": "lost",
}
METHODS = ("overlap", "tfidf", "bm25", "top_two", "context")


def _refs(row: dict, method: str) -> list[int]:
    val = row[method]
    if isinstance(val, list):
        return val
    return [val] if val else []


def _scores(items: list[dict]) -> dict:
    measures = {}
    for name in METHODS:
        hits = sum(r["target"] in _refs(r, name) for r in items)
        count = sum(len(_refs(r, name)) for r in items)
        measures[name] = {
            "hits": hits,
            "lines": count,
            "recall": round(hits / len(items), 5),
            "single_reference_precision": round(hits / count, 5) if count else None,
        }
    return measures


def _intervals(rows: list[dict]) -> dict:
    """Resample whole cases, using identical draws for each index."""
    ids = sorted({r["case"] for r in rows})
    clusters = [[r for r in rows if r["case"] == i] for i in ids]
    rng = random.Random(SEED)
    names = (*METHODS, "tfidf_minus_overlap")
    estimates = {key: [] for key in names}
    for _ in range(REPEATS):
        draw = [
            r for cluster in rng.choices(clusters, k=len(clusters)) for r in cluster
        ]
        for key in METHODS:
            estimates[key].append(
                sum(r["target"] in _refs(r, key) for r in draw) / len(draw)
            )
        estimates["tfidf_minus_overlap"].append(
            estimates["tfidf"][-1] - estimates["overlap"][-1]
        )
    return {
        key: [
            round(sorted(values)[i], 5)
            for i in (int(0.025 * REPEATS), int(0.975 * REPEATS) - 1)
        ]
        for key, values in estimates.items()
    }


def fingerprint(bank: dict) -> dict:
    base = Path(__file__).resolve().parent
    code = hashlib.sha256()
    for module in sorted(base.glob("*.py")):
        code.update(module.name.encode())
        code.update(module.read_text(encoding="utf-8").encode())
    canonical = json.dumps(
        bank, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return {
        "dataset_sha256": hashlib.sha256(canonical.encode()).hexdigest(),
        "software_sha256": code.hexdigest(),
        "bm25_k1": BM25_K1,
        "bm25_b": BM25_B,
        "max_context_lines": MAX_LINKS,
        "draws": REPEATS,
        "seed": SEED,
    }


def detailed(bank: dict | None = None) -> dict:
    if bank is None:
        bank = cases()
    if not bank:
        raise ValueError("No annotated synthetic cases")
    rows = records(bank)
    groups = {
        label: [r for r in rows if r["gold"] == label]
        for label in sorted({r["gold"] for r in rows})
    }
    resolved = [r for r in rows if r["state"] not in UNCERTAIN]
    correct = sum(EXPECTED[r["state"]] == r["gold"] for r in resolved)
    return {
        "scope": "Synthetic retrieval and tentative text cues only",
        "manifest": fingerprint(bank),
        "cases": len(bank),
        "claims": len(rows),
        "retrieval": _scores(rows),
        "case_bootstrap_95": _intervals(rows),
        "by_key_label": {
            k: dict(claims=len(group), **_scores(group)) for k, group in groups.items()
        },
        "provisional_verification": {
            "state_counts": dict(sorted(Counter(r["state"] for r in rows).items())),
            "issued": len(resolved),
            "correct_when_issued": correct,
            "selective_accuracy": round(correct / len(resolved), 5)
            if resolved
            else None,
            "abstained": len(rows) - len(resolved),
            "flawed_among_abstentions": sum(
                r["gold"] != "keep" and r["state"] in UNCERTAIN for r in rows
            ),
            "false_issue_cues": sum(
                r["gold"] == "keep" and r["state"] != "Supported" for r in resolved
            ),
            "unsupported_declared_supported": sum(
                r["gold"] != "keep" and r["state"] == "Supported" for r in resolved
            ),
            "abstention_precision": None,
            "omission_recall": None,
            "reason": "No independent abstention or omission labels.",
        },
    }
