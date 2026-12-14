"""Transparent English cues for a fictional review exercise.

These patterns locate review candidates. They never calculate doses, interpret
laboratory values, authorize actions or replace contextual clinical judgment.
"""

from __future__ import annotations

import re

from .legacy import terms

CONDITION = re.compile(
    r"\b(?:if|unless|depends?|dependent|depending|subject to|provided that|"
    r"conditional|contingent|only|in case|until|pending|as long as|would|may|"
    r"might|possibly|perhaps|could|should|not yet|to be confirmed|"
    r"by(?=\s+(?:\d|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"today|tomorrow|tonight|noon|midnight|the end of)))\b",
    re.IGNORECASE,
)
NEGATION = re.compile(
    r"\b(?:no|not|never|neither|without|denies|denied|cannot|unable|none|"
    r"unchanged|declined|refused|can['’]t|[a-z]+n['’]t)\b",
    re.IGNORECASE,
)
CORRECTION = re.compile(
    r"\b(?:actually|correction|corrected|meant|instead|rather than|to clarify|"
    r"rescheduled|changed to|update|revised|amended|sorry)\b",
    re.IGNORECASE,
)
QUANTITY = re.compile(r"(?<!\w)\d+(?:[.:/-]\d+)*(?:\s?(?:am|pm)\b)?", re.IGNORECASE)
UNITS = re.compile(
    r"(?<![a-z])(?:mg|mcg|kg|g|mL|L|IU|mmol|units?|µg|μg|mmHg|cm|mm)\b|%", re.IGNORECASE
)
FREQUENCY = re.compile(
    r"\b(?:daily|weekly|nightly|once|twice|thrice|hourly|every|bid|tid|qid|q\d+h|prn|per day)\b",
    re.IGNORECASE,
)
DATES = re.compile(
    r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"jan(?:uary)?|feb(?:ruary)?|march|april|may|june|july|august|september|october|november|december|"
    r"noon|midnight|today|tomorrow|yesterday|tonight|morning|afternoon|evening|"
    r"next week|last week|before|after|until|\d{1,2}\s?(?:am|pm)|"
    r"\d{1,4}[-/:]\d{1,2}(?:[-/]\d{2,4})?)\b",
    re.IGNORECASE,
)
LATERALITY = re.compile(r"\b(?:left|right|bilateral|both sides?|unilateral)\b", re.IGNORECASE)
ROUTE = re.compile(
    r"\b(?:oral|orally|by mouth|intravenous|intramuscular|iv|im|topical|subcutaneous|inhaled|sublingual|intranasal|route of administration)\b",
    re.IGNORECASE,
)
DRUG = re.compile(
    r"\b(?:drugs?|medications?|medicines?|tablets?|doses?|dosing|dosage|capsules?|prescri\w+|refill|injections?)\b",
    re.IGNORECASE,
)
PROTECTED = {
    "Number or quantity": QUANTITY,
    "Date or time": DATES,
    "Unit": UNITS,
    "Medicine or dose": DRUG,
    "Route": ROUTE,
    "Frequency": FREQUENCY,
    "Side": LATERALITY,
    "Allergy": re.compile(r"\b(?:allerg\w+|anaphyl\w+|intoleran\w+)\b", re.IGNORECASE),
    "Pregnancy": re.compile(r"\b(?:pregnan\w+|gestation\w+)\b", re.IGNORECASE),
    "Consent": re.compile(
        r"\b(?:consent\w*|permission|authori[zs]\w+|agreed|refused)\b", re.IGNORECASE
    ),
    "Negation": NEGATION,
}
DIRECTIONS = re.compile(r"\b(?:east|west|north|south)\b", re.IGNORECASE)
DAYS = re.compile(
    r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|today|tomorrow|yesterday)\b",
    re.IGNORECASE,
)
FACTS = (QUANTITY, UNITS, DAYS, LATERALITY, DIRECTIONS, FREQUENCY)


def cues_for(text: str) -> list[str]:
    return [name for name, pattern in PROTECTED.items() if pattern.search(text)]


def tokens(text: str) -> tuple[str, ...]:
    """Keep negatives, numbers, function words and token order for verbatim checks."""
    return tuple(re.findall(r"\b\w+(?:[./:-]\d+)*\b|%", text.casefold()))


def topic(text: str) -> set[str]:
    blocked = {
        "no",
        "not",
        "never",
        "if",
        "until",
        "can",
        "please",
        "may",
        "only",
        "every",
        "both",
        "might",
        "instead",
        "after",
        "before",
        "when",
        "pm",
        "am",
    }
    return {t for t in terms(text) if len(t) > 1 and t not in blocked and not t.isnumeric()}


def incompatible(a: str, b: str) -> bool:
    """Identify disjoint value sets on one dimension. No unit conversion."""
    for pattern in FACTS:

        def facts(s: str, pattern=pattern) -> set[str]:
            return {m.group().replace(" ", "").lower() for m in pattern.finditer(s)}

        left, right = facts(a), facts(b)
        if left and right and left.isdisjoint(right):
            return True
    return False


def opposite(a: str, b: str) -> bool:
    return bool(NEGATION.search(a)) != bool(NEGATION.search(b))
