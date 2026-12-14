"""Offline tools for reference annotation and legacy session replay."""

from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path
from statistics import NormalDist

from .legacy import LABELS, compile_study, report
from .metrics import SEED


def blank_packet(bank: dict, seed: int = SEED) -> list[dict]:
    """Remove reference labels, rationales and ranker suggestions, then shuffle."""
    output = []
    for cid, case in bank.items():
        for i, claim in enumerate(case["claims"], 1):
            output.append(
                {
                    "item": f"{cid}-{i}",
                    "turns": case["turns"],
                    "claim": claim["text"],
                    "label": None,
                    "ref": None,
                }
            )
    random.Random(seed).shuffle(output)
    return output


def _ratings(packet: list[dict]) -> dict:
    out = {}
    if not isinstance(packet, list) or not packet:
        raise ValueError("Expected a nonempty annotation packet")
    for row in packet:
        if not isinstance(row, dict):
            raise TypeError("Invalid packet row")
        key, ref, label = row.get("item"), row.get("ref"), row.get("label")
        turns, claim = row.get("turns"), row.get("claim")
        if (
            not isinstance(key, str)
            or not key
            or key in out
            or not isinstance(label, str)
            or label not in LABELS
            or not isinstance(turns, list)
            or type(ref) is not int
            or not 1 <= ref <= len(turns)
            or not isinstance(claim, str)
            or not claim
        ):
            raise ValueError(
                "Each item needs a unique ID, original text, label and valid line number"
            )
        out[key] = row
    return out


def agreement(first: list[dict], second: list[dict]) -> dict:
    """Unweighted Cohen kappa for categorical labels. Ref agreement is separate."""
    a, b = _ratings(first), _ratings(second)
    if a.keys() != b.keys() or any(
        a[key][kind] != b[key][kind] for key in a for kind in ("turns", "claim")
    ):
        raise ValueError("Both packets must rate the same items and text")
    n = len(a)
    ac, bc = (Counter(r["label"] for r in data.values()) for data in (a, b))
    chance = sum(ac[k] * bc[k] for k in LABELS) / (n * n)
    same = sum(a[k]["label"] == b[k]["label"] for k in a) / n
    return {
        "items": n,
        "observed": same,
        "expected": chance,
        "kappa": (same - chance) / (1 - chance) if chance < 1 else None,
        "reference_agreement": sum(a[k]["ref"] == b[k]["ref"] for k in a) / n,
        "adjudicate": sorted(
            k for k in a if any(a[k][f] != b[k][f] for f in ("label", "ref"))
        ),
    }


def detection(tp: int, fp: int, fn: int, tn: int) -> dict:
    """Half-count correction keeps z scores finite at all-flag and all-keep extremes."""
    if (
        any(type(x) is not int or x < 0 for x in (tp, fp, fn, tn))
        or tp + fn == 0
        or tn + fp == 0
    ):
        raise ValueError("Expected nonnegative counts with positive and negative cases")
    z = NormalDist().inv_cdf
    hit = z((tp + 0.5) / (tp + fn + 1))
    false = z((fp + 0.5) / (fp + tn + 1))
    return {
        "d_prime": round(hit - false, 5),
        "criterion": round(-0.5 * (hit + false), 5),
        "false_flag_rate": fp / (fp + tn),
    }


def analyse(session: dict) -> dict:
    scores = report(session, compile_study())
    for result in scores.values():
        result.update(detection(*(result[key] for key in ("tp", "fp", "fn", "tn"))))
        result["mean_ms_per_statement"] = result["mean_ms"] / 4
    return scores


def read_json(path: Path):
    if path.stat().st_size > 2_000_000:
        raise ValueError("Expected a local research export under 2 MB")
    return json.loads(path.read_text(encoding="utf-8"))
