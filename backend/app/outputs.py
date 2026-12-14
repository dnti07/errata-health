"""Explicit response allowlists. The browser never needs reference labels or secret hashes."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class Output(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Mode(Output):
    demo: bool


class Session(Output):
    role: Literal["patient", "clinician", "laboratory", "governance"]
    csrf: str


class Saved(Output):
    version: int


class Signed(Saved):
    signed_at: str


class Event(Output):
    status: str
    at: str


class Report(Saved):
    id: str
    status: Literal["ordered", "received", "verified", "released"]
    name: str
    value: str | None
    unit: str
    reference: str
    urgent: bool
    acknowledged: bool
    events: list[Event]


class Inquiry(Output):
    id: int
    case_id: str
    claim_id: int
    reason: str
    reply: str | None


class Header(Saved):
    id: str
    state: Literal["draft", "signed"]
    title: str


class Published(Header):
    state: Literal["signed"]
    summary: list[str]
    signed_at: str


class Claim(Output):
    id: int
    text: str
    state: str
    high_risk: bool
    cues: list[str]
    sources: list[int]


class Choice(Output):
    claim_id: int
    action: Literal["keep", "flag", "edit"]
    text: str
    confirmed: bool


class Note(Header):
    turns: list[str]
    claims: list[Claim]
    omissions: list[int]
    decisions: list[Choice]
    summary: list[str]
    signed_at: str | None
    model: str


class Revision(Saved):
    decisions: list[Choice]
    at: str


class History(Output):
    revisions: list[Revision]


class Activity(Output):
    id: int
    actor: str
    action: str
    target: str
    at: str


class Oversight(Output):
    role: Literal["governance"]
    assistance: bool
    audit: list[Activity]
    integrity: bool
    benchmark: dict[str, int]


class Patient(Output):
    role: Literal["patient"]
    notes: list[Published]
    requests: list[Inquiry]
    results: list[Report]
    consent: bool


class Clinic(Output):
    role: Literal["clinician"]
    cases: list[Header]
    requests: list[Inquiry]
    results: list[Report]
    assistance: bool


class Laboratory(Output):
    role: Literal["laboratory"]
    results: list[Report]


Workspace = Annotated[Oversight | Patient | Clinic | Laboratory, Field(discriminator="role")]


class Changed(Saved):
    id: str


class Created(Output):
    id: int


class Answered(Created):
    resolved: bool


class Ended(Output):
    ended: bool


class Permission(Output):
    consent: bool


class Switch(Output):
    assistance: bool
