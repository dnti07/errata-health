"""Inspection rules for scripted, one-claim-per-row notes.

Evidence retrieval, tentative classification and reverse coverage are separate.
Only text crosses the inference boundary. No training or ground-truth features.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Literal, TypedDict

from .cues import (
    CONDITION,
    CORRECTION,
    NEGATION,
    PROTECTED,
    cues_for,
    incompatible,
    opposite,
    tokens,
    topic,
)
from .retrieval import Retriever, checked_retrieval, tfidf

State = Literal[
    "Supported",
    "Contradicted",
    "Changed fact",
    "Added detail",
    "Dropped condition",
    "Missing source",
    "Conflicting evidence",
    "Ambiguous",
]
UNCERTAIN = frozenset({"Missing source", "Conflicting evidence", "Ambiguous"})
MAX_LINKS = 3
_RULED_OUT = re.compile(
    r"\b(?:unconditional|without (?:any )?conditions|guaranteed)\b", re.IGNORECASE
)


class Claim(TypedDict):
    id: int
    text: str
    high_risk: bool
    cues: list[str]
    sources: list[int]
    state: State


class Inspection(TypedDict):
    claims: list[Claim]
    omissions: list[int]


def _shared(a: str, b: str) -> bool:
    """Soft topic check for finding another turn about the candidate."""
    x, y = topic(a), topic(b)
    if not x or not y:
        return False
    return len(x & y) / min(len(x), len(y)) >= 0.5


def _context(query: str, docs: Sequence[str], first: int) -> list[int]:
    """Start from the lexical match, then search for qualifications or conflicts.

    An adjacent response can refer back using only a pronoun. A distant turn
    must share a topic or carry an explicit correction with incompatible facts.
    """
    anchor = docs[first - 1]
    other: list[tuple[int, int]] = []
    for i, doc in enumerate(docs, 1):
        if i == first:
            continue
        same = _shared(doc, anchor) or _shared(query, doc)
        if CORRECTION.search(doc) and (
            same
            or incompatible(anchor, doc)
            or (i == first + 1 and not CONDITION.search(doc))
        ):
            priority = 0
        elif same and (opposite(doc, anchor) or incompatible(doc, anchor)):
            priority = 1
        elif CONDITION.search(doc) and (
            same
            or (i == first + 1 and (anchor.endswith("?") or CONDITION.search(anchor)))
        ):
            priority = 2
        elif i == first + 1 and NEGATION.search(doc) and (same or anchor.endswith("?")):
            priority = 3
        else:
            continue
        other.append((priority, i))
    return sorted([first] + [i for _, i in sorted(other)[: MAX_LINKS - 1]])


def _state(text: str, primary: str, evidence: Sequence[str]) -> State:
    if not evidence:
        return "Missing source"
    for extra in evidence:
        if extra == primary:
            continue
        if (
            CORRECTION.search(extra)
            or CORRECTION.search(primary)
            or _shared(primary, extra)
        ) and (opposite(extra, primary) or incompatible(extra, primary)):
            return "Conflicting evidence"
    # A condition in the request or reply can qualify the entire sentence.
    if any(CONDITION.search(s) for s in evidence) and (
        not CONDITION.search(text) or _RULED_OUT.search(text)
    ):
        return "Dropped condition"
    if incompatible(primary, text):
        return "Changed fact"
    if opposite(primary, text):
        return "Contradicted"
    if any(CORRECTION.search(s) for s in evidence):
        return "Ambiguous"
    # Support requires a literal match or an exact clause before “and”. Even then the reviewer must decide.
    words = tokens(text)
    source_words = tokens(primary)
    prefix = source_words[: len(words)] == words and source_words[
        len(words) : len(words) + 1
    ] == ("and",)
    if (
        words
        and (words == source_words or prefix)
        and not primary.rstrip().endswith("?")
    ):
        return "Supported"
    vocabulary = set().union(*(topic(s) for s in evidence))
    unseen = topic(text) - vocabulary
    if len(unseen) >= 2 and len(unseen) * 2 > len(topic(text)):
        return "Added detail"
    return "Ambiguous"


def inspect_claim(
    text: str,
    docs: Sequence[str],
    number: int = 1,
    retriever: Retriever = tfidf,
) -> Claim:
    """Return one-based evidence references and an uncalibrated reviewer cue."""
    if (
        not isinstance(text, str)
        or not text.strip()
        or type(number) is not int
        or number < 1
    ):
        raise ValueError("Expected a nonempty statement and a positive integer ID")
    if isinstance(docs, (bytes, str)) or not all(
        isinstance(s, str) and s.strip() for s in docs
    ):
        raise ValueError("Turn text must be nonempty")
    ranks = checked_retrieval(retriever, text, docs)
    refs = _context(text, docs, ranks[0]) if ranks else []
    evidence = [docs[i - 1] for i in refs]
    state = _state(text, docs[ranks[0] - 1] if ranks else "", evidence)
    combined = "\n".join([text, *evidence])
    cues = cues_for(combined)
    high_risk = bool(cues) or state not in {"Supported", "Ambiguous"}
    if CONDITION.search(combined):
        cues.append("Condition or uncertainty")
        high_risk = True
    if CORRECTION.search(combined):
        cues.append("Possible correction")
        high_risk = True
    if state == "Missing source":
        cues.append("No shared terms")
    if state == "Ambiguous" and not cues:
        cues.append("Meaning needs review")
    return Claim(
        id=number, text=text, high_risk=high_risk, cues=cues, sources=refs, state=state
    )


def omission_candidates(docs: Sequence[str], statements: Sequence[str]) -> list[int]:
    """Show low-coverage turns and lost cues, even when the link finder hit them."""
    candidates = []
    for i, line in enumerate(docs, 1):
        subjects = topic(line)
        matches = [s for s in statements if subjects.intersection(topic(s))]
        cue_lost = any(
            mark.search(line) and not any(mark.search(s) for s in matches)
            for mark in (CONDITION, CORRECTION, *PROTECTED.values())
        )
        if not matches or cue_lost:
            candidates.append(i)
    return candidates


def inspect_case(case: dict) -> Inspection:
    """Pass only turn and statement text into ranking and cue generation."""
    try:
        docs = [
            turn[1]
            for turn in case["turns"]
            if isinstance(turn, (tuple, list)) and len(turn) == 2
        ]
        text = [row["text"] for row in case["claims"]]
        if len(docs) != len(case["turns"]) or not docs or not text:
            raise ValueError("Expected turns and statements")
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError("Malformed scripted case") from exc
    claims = [inspect_claim(s, docs, i) for i, s in enumerate(text, 1)]
    return Inspection(claims=claims, omissions=omission_candidates(docs, text))
