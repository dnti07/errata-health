"""Business invariants for note revisions, publication and patient questions."""

import json
from sqlite3 import Connection, Row
from typing import Any

from fastapi import HTTPException

from services.verification import inspect_case

from .database import archive, encode, record, snapshot_hash, utc
from .schemas import Attestation, Correction, Review


def get_note(db: Connection, cid: str) -> Row:
    row = db.execute("SELECT * FROM notes WHERE id=?", (cid,)).fetchone()
    if not row:
        raise HTTPException(404, "Unknown note.")
    return row


def enabled(db: Connection) -> bool:
    return db.execute("SELECT count(*) FROM settings WHERE enabled=1").fetchone()[0] == 2


def toggle(db: Connection, role: str, key: str, active: bool) -> dict:
    previous = enabled(db)
    db.execute("UPDATE settings SET enabled=? WHERE key=?", (int(active), key))
    if previous != enabled(db):
        # Clear attestations when the evidence context changes, retaining edited text.
        for draft in db.execute("SELECT * FROM notes WHERE state='draft'").fetchall():
            marks = json.loads(draft["decisions"])
            for mark in marks:
                mark["confirmed"] = False
            db.execute(
                "UPDATE notes SET version=version+1, decisions=? WHERE id=?",
                (encode(marks), draft["id"]),
            )
            archive(db, draft["id"])
    record(db, role, key + (".enabled" if active else ".disabled"), "source-links")
    return {key: active}


def describe(row: Row, assist: bool) -> dict[str, Any]:
    turns = json.loads(row["turns"])
    original = json.loads(row["claims"])
    if assist:
        data = inspect_case(
            {
                "turns": [t.split(": ", 1) for t in turns],
                "claims": [{"text": t} for t in original],
            }
        )
    else:
        data = {
            "claims": [
                {
                    "id": i,
                    "text": t,
                    "high_risk": True,
                    "cues": ["Confirm manually"],
                    "sources": [],
                    "state": "Manual review",
                }
                for i, t in enumerate(original, 1)
            ],
            "omissions": list(range(1, len(turns) + 1)),
        }
    return {
        **{k: row[k] for k in ("id", "title", "state", "version", "signed_at", "model")},
        **data,
        "turns": turns,
        "decisions": json.loads(row["decisions"]),
        "summary": json.loads(row["summary"]),
    }


def editable(db: Connection, cid: str, version: int) -> Row:
    row = get_note(db, cid)
    if row["state"] != "draft":
        raise HTTPException(
            409,
            "Signed notes are locked. A question can be answered through an addendum.",
        )
    if version != row["version"]:
        raise HTTPException(409, "The note or consent changed. Reload before reviewing again.")
    return row


def save(db: Connection, cid: str, payload: Review) -> dict:
    row = editable(db, cid, payload.version)
    originals = json.loads(row["claims"])
    ids = [d.claim_id for d in payload.decisions]
    if len(set(ids)) != len(ids) or max(ids, default=0) > len(originals):
        raise HTTPException(
            422, "Each decision must refer to a different statement in this note."
        )
    decisions = []
    for item in sorted(payload.decisions, key=lambda d: d.claim_id):
        d = item.model_dump()
        if item.action != "edit":
            d["text"] = ""
        elif d["text"] == originals[item.claim_id - 1]:
            raise HTTPException(422, "An edit must change the original wording.")
        decisions.append(d)
    db.execute(
        "UPDATE notes SET version=version+1, decisions=? WHERE id=?",
        (encode(decisions), cid),
    )
    archive(db, cid)
    record(db, "clinician", "review.saved", f"{cid}/v{payload.version + 1}")
    return {"version": payload.version + 1}


def sign(db: Connection, cid: str, payload: Attestation) -> dict:
    row = editable(db, cid, payload.version)
    note = describe(row, enabled(db))
    if not payload.attest or not payload.omissions_checked:
        raise HTTPException(
            422, "Check the transcript for omissions and confirm responsibility."
        )
    if len(note["claims"]) != len(note["decisions"]):
        raise HTTPException(409, "Save a decision for every statement before signing.")
    final = []
    for item, decision in zip(note["claims"], note["decisions"], strict=True):
        if decision["action"] == "flag" or decision["claim_id"] != item["id"]:
            raise HTTPException(409, "Resolve flagged statements and save before signing.")
        if (item["high_risk"] or decision["action"] == "edit") and not decision["confirmed"]:
            raise HTTPException(409, f"Confirm statement {item['id']} before signing.")
        final.append(decision["text"] if decision["action"] == "edit" else item["text"])
    signed = dict(row)
    signed.update(
        version=row["version"] + 1,
        summary=encode(final),
        signed_at=utc(),
        signed_by="clinician",
    )
    signed["signature"] = snapshot_hash(signed)
    db.execute(
        """UPDATE notes SET version=:version,summary=:summary,signed_at=:signed_at,
        signed_by=:signed_by,state='signed',signature=:signature WHERE id=:id""",
        signed,
    )
    archive(db, cid)
    record(db, "clinician", "review.signed", f"{cid}/v{signed['version']}")
    return {"version": signed["version"], "signed_at": signed["signed_at"]}


def ask(db: Connection, question: Correction) -> dict:
    row = get_note(db, question.case_id)
    if row["state"] != "signed" or len(json.loads(row["summary"])) < question.claim_id:
        raise HTTPException(404, "Signed statement not found.")
    if db.execute(
        "SELECT 1 FROM requests WHERE case_id=? AND claim_id=? AND reply IS NULL",
        (question.case_id, question.claim_id),
    ).fetchone():
        raise HTTPException(409, "A question is already open for this statement.")
    cursor = db.execute(
        "INSERT INTO requests(case_id,claim_id,reason,created_at) VALUES(?,?,?,?)",
        (question.case_id, question.claim_id, question.reason, utc()),
    )
    record(
        db,
        "patient",
        "correction.requested",
        f"{question.case_id}/{question.claim_id}/{cursor.lastrowid}",
    )
    return {"id": cursor.lastrowid}


def answer(db: Connection, request_id: int, reply: str) -> dict:
    result = db.execute(
        "UPDATE requests SET reply=?, resolved_at=? WHERE id=? AND reply IS NULL",
        (reply, utc(), request_id),
    )
    if not result.rowcount:
        raise HTTPException(409, "This request is absent or already answered.")
    record(db, "clinician", "correction.answered", f"request/{request_id}")
    return {"id": request_id, "resolved": True}
