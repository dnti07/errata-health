"""Development ports. Every demonstration source is a local, fictional fixture."""

from __future__ import annotations

from base64 import b64encode
from dataclasses import dataclass
from typing import Protocol

from services.verification import cases


@dataclass(frozen=True)
class Script:
    id: str
    title: str
    turns: tuple[str, ...]
    claims: tuple[str, ...]
    source_version: str


class DraftSource(Protocol):
    def load(self, case_id: str) -> Script: ...


class ScriptedSource:
    """Drop the annotation key and reference spans before application storage."""

    def __init__(self):
        self._cases = cases()

    def load(self, case_id: str) -> Script:
        case = self._cases[case_id]
        turns = tuple(
            ("Clinic" if who == "D" else "Patient") + ": " + line
            for who, line in case["turns"]
        )
        return Script(
            case_id,
            case["name"],
            turns,
            tuple(c["text"] for c in case["claims"]),
            "scripted-errata-1.0",
        )


@dataclass(frozen=True)
class ReleasedText:
    case_id: str
    version: int
    summary: tuple[str, ...]
    signed_at: str


class DocumentSink(Protocol):
    def render(self, document: ReleasedText) -> dict: ...


class ExampleDocumentReference:
    """Illustrate an R4 resource locally. No external endpoint or profile claim."""

    def render(self, document: ReleasedText) -> dict:
        if not document.signed_at or not document.summary:
            raise ValueError("Require a signed synthetic summary.")
        text = "FICTIONAL EXERCISE ONLY\n" + "\n".join(document.summary)
        return {
            "resourceType": "DocumentReference",
            "id": f"exercise-{document.case_id}-v{document.version}",
            "status": "current",
            "docStatus": "final",
            "description": "Synthetic teaching record. No clinical use.",
            "date": document.signed_at,
            "content": [
                {
                    "attachment": {
                        "contentType": "text/plain",
                        "language": "en",
                        "title": "Fictional visit summary",
                        "data": b64encode(text.encode("utf-8")).decode("ascii"),
                    }
                }
            ],
        }
