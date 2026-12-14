"""Errata 1.0 | Data, lexical retrieval, experiment design and score calculation.

Everything in this module runs on the Python standard library. The retrieval
function accepts strings only. Labels and editor-assigned references enter
later, during evaluation. There is no patient data or external API.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from hashlib import sha256
from itertools import product
from math import log, sqrt
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
MODES = ("plain", "linked")
LABELS = {
    "keep": "Supported",
    "conflict": "Contradiction",
    "added": "Unstated detail",
    "lost": "Missing condition",
}
VERSION = "1.0"
STOP = frozenset(
    [
        "a",
        "an",
        "the",
        "it",
        "its",
        "that",
        "to",
        "of",
        "for",
        "on",
        "from",
        "in",
        "and",
        "or",
        "by",
        "be",
        "are",
        "with",
        "were",
        "this",
        "my",
        "i",
        "we",
        "can",
        "will",
        "at",
        "is",
        "as",
        "do",
        "you",
        "have",
        "has",
        "me",
        "our",
        "your",
        "would",
        "please",
        "if",
        "when",
        "was",
        "their",
        "had",
        "been",
        "they",
        "patient",
        "staff",
        "desk",
    ]
)


def cases(path=ROOT / "benchmarks" / "cases.txt"):
    """Read the short, editable source format. Turn numbers are one-based."""
    result = {}
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        header, records = block.split("\n", 1)
        cid, name = header.split(" | ")
        script, rows = records.split("\n---\n")
        turns = [line.split(" | ") for line in script.splitlines()]
        claims = []
        for line in rows.splitlines():
            ref, label, claim, *reason = line.split(" | ")
            if (
                label not in LABELS
                or len(reason) != int(label != "keep")
                or not 1 <= int(ref) <= len(turns)
                or not claim
            ):
                raise ValueError(f"Bad claim in {cid}: {line}")
            claims.append(
                {
                    "ref": int(ref),
                    "label": label,
                    "text": claim,
                    "why": reason[0] if reason else "",
                }
            )
        if (
            cid in result
            or not re.fullmatch("C[0-9]{2}", cid)
            or len(turns) != 6
            or len(claims) != 4
            or any(r not in ("P", "D") or not t for r, t in turns)
        ):
            raise ValueError(f"Invalid case {cid}")
        result[cid] = {"name": name, "turns": turns, "claims": claims}
    return result


def terms(sentence):
    return [
        w
        for w in re.findall(r"[a-z0-9]+", sentence.lower())
        if w not in STOP and w != "s"
    ]


def rank(query, documents):
    """Smoothed local TF-IDF cosine, with a stable earlier-turn tie break."""
    words = [terms(d) for d in documents]
    df = Counter(w for row in words for w in set(row))
    idf = {w: 1 + log((1 + len(documents)) / (1 + n)) for w, n in df.items()}

    def unit(row):
        coords = {w: n * idf[w] for w, n in Counter(row).items() if w in idf}
        norm = sqrt(sum(x * x for x in coords.values())) or 1
        return {w: v / norm for w, v in coords.items()}

    q = unit(terms(query))

    def score(row):
        return sum(v * q.get(w, 0) for w, v in unit(row).items())

    scores = [score(row) for row in words]
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    return [(i + 1, scores[i]) for i in order]


def benchmark(bank):
    """Compare TF-IDF with unigram overlap and the uniform chance expectation."""
    rows = []
    for cid, case in bank.items():
        docs = [text for _, text in case["turns"]]
        for index, claim in enumerate(case["claims"], 1):
            query = claim["text"]
            ranked = rank(query, docs)
            overlap = [len(set(terms(query)) & set(terms(line))) for line in docs]
            baseline = 1 + overlap.index(max(overlap)) if max(overlap) else 0
            target = claim["ref"]
            positive = [i for i, similarity in ranked if similarity > 0]
            rows.append(
                {
                    "case": cid,
                    "claim": index,
                    "label": claim["label"],
                    "target": target,
                    "baseline": baseline,
                    "link": positive[0] if positive else 0,
                    "similarity": round(ranked[0][1], 5),
                    "rank": (positive.index(target) + 1 if target in positive else 0),
                }
            )

    def metrics(items):
        return {
            "n": len(items),
            "top1": sum(r["rank"] == 1 for r in items),
            "top2": sum(0 < r["rank"] <= 2 for r in items),
            "overlap": sum(r["baseline"] == r["target"] for r in items),
            "abstain": sum(r["link"] == 0 for r in items),
            "chance": round(sum(1 / len(bank[r["case"]]["turns"]) for r in items), 4),
        }

    groups = {
        label: metrics([r for r in rows if r["label"] == label]) for label in LABELS
    }
    groups["errors"] = metrics([r for r in rows if r["label"] != "keep"])
    return dict(rows=rows, **metrics(rows), groups=groups)


def schedules(bank):
    """Enumerate every route, balancing case, position, mode and issue types.

    Each consecutive pair of IDs shares a label profile. Pick one pair from
    each tier. Interleave them so pair members occupy opposite interfaces.
    """
    pairs = []
    for i in range(1, 13, 2):
        a, b = f"C{i:02}", f"C{i + 1:02}"

        def profile(cid):
            return Counter(c["label"] for c in bank[cid]["claims"])

        if profile(a) != profile(b) or profile(a)["keep"] != (3 if i < 7 else 2):
            raise ValueError(f"Unbalanced pair {a}, {b}")
        pairs.append((a, b))
    routes = []
    for a, b, x, y, swap, start in product(
        pairs[:3], pairs[3:], range(2), range(2), range(2), range(2)
    ):
        first, second = (a[x], a[1 - x]), (b[y], b[1 - y])
        if swap:
            first, second = second, first
        order = [first[0], second[0], first[1], second[1]]
        modes = [MODES[i] for i in (start, 1 - start, 1 - start, start)]
        routes.append([[cid, mode] for cid, mode in zip(order, modes)])
    return routes


def confusion(claims, mask):
    """Four bits, least significant bit first. A set bit means flag."""
    if type(mask) is not int or not 0 <= mask <= 15:
        raise ValueError("Flag mask must be a four-bit integer.")
    cells = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    for i, item in enumerate(claims):
        flag = bool(mask & (1 << i))
        error = item["label"] != "keep"
        cells[("t" if flag == error else "f") + ("p" if flag else "n")] += 1
    return cells


def compile_study():
    bank = cases()
    metrics = benchmark(bank)
    for r in metrics["rows"]:
        bank[r["case"]]["claims"][r["claim"] - 1]["link"] = r["link"]
    # Static hosts can look up any possible response with no Python server.
    for case in bank.values():
        case["scores"] = [confusion(case["claims"], i) for i in range(16)]
    revision = sha256(json.dumps(bank, sort_keys=True).encode()).hexdigest()[:12]
    return {
        "version": VERSION,
        "revision": revision,
        "labels": LABELS,
        "cases": bank,
        "routes": schedules(bank),
        "benchmark": metrics,
    }


def replay(session, study):
    """Validate an untrusted export, then rescore from the original answer key."""
    if (
        not isinstance(session, dict)
        or session.get("revision") != study["revision"]
        or session.get("version") != study["version"]
    ):
        raise ValueError("Study version or revision mismatch.")
    route = session.get("route")
    if type(route) is not int or not 0 <= route < len(study["routes"]):
        raise ValueError("Invalid route.")
    attempts = session.get("attempts")
    if not isinstance(attempts, list) or len(attempts) != 4:
        raise ValueError("Expected four completed notes.")
    rows = []
    for (cid, mode), record in zip(study["routes"][route], attempts):
        if not isinstance(record, dict) or (record.get("case"), record.get("mode")) != (
            cid,
            mode,
        ):
            raise ValueError("Case or condition does not match the route.")
        ms, views = record.get("ms"), record.get("opened")
        if type(ms) is not int or not 0 <= ms <= 2**53 - 1:
            raise ValueError(
                "Elapsed time must be a nonnegative integer in milliseconds."
            )
        claims = study["cases"][cid]["claims"]
        cells = confusion(claims, record.get("mask"))
        if (
            type(views) is not int
            or not 0 <= views <= 15
            or (views and mode == "plain")
        ):
            raise ValueError("Invalid hint mask.")
        for idx, claim in enumerate(claims):
            if (views & (1 << idx)) and not claim["link"]:
                raise ValueError("No link available.")
        rows.append(dict(case=cid, mode=mode, ms=ms, opens=views.bit_count(), **cells))
    return rows


def measure(rows):
    tp, fp, fn, tn = (sum(r[key] for r in rows) for key in ("tp", "fp", "fn", "tn"))
    return {
        "notes": len(rows),
        "mean_ms": mean(r["ms"] for r in rows),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "recall": tp / (tp + fn),
        "precision": tp / (tp + fp) if tp + fp else None,
        "accuracy": (tp + tn) / (tp + fp + fn + tn),
        "opens": sum(r["opens"] for r in rows),
    }


def report(session, study):
    rows = replay(session, study)
    return {
        **{mode: measure([r for r in rows if r["mode"] == mode]) for mode in MODES},
        "total": measure(rows),
    }
