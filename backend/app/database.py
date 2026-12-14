"""One synthetic patient and four roles per installation. Keep writes serial."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"
ROLES = ("patient", "clinician", "laboratory", "governance")
MODEL = "scripted-errata-1.0"


def utc() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def encode(data: object) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(data: object) -> str:
    return hashlib.sha256(encode(data).encode()).hexdigest()


@contextmanager
def transaction(path: Path) -> Iterator[sqlite3.Connection]:
    db = sqlite3.connect(path, timeout=5, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    try:
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def record(db: sqlite3.Connection, actor: str, action: str, target: str) -> None:
    last = db.execute("SELECT digest FROM audit ORDER BY id DESC LIMIT 1").fetchone()
    fields = [actor, action, target, utc(), last[0] if last else "0" * 64]
    db.execute(
        "INSERT INTO audit(actor,action,target,at,previous,digest) VALUES (?,?,?,?,?,?)",
        [*fields, digest(fields)],
    )


def check_chain(db: sqlite3.Connection) -> bool:
    cursor = "0" * 64
    for row in db.execute("SELECT * FROM audit ORDER BY id"):
        if cursor != row["previous"] or digest(list(row)[1:-1]) != row["digest"]:
            return False
        cursor = row["digest"]
    for row in db.execute("SELECT * FROM notes WHERE state='signed'"):
        if row["signature"] != snapshot_hash(row):
            return False
    return True


def snapshot_hash(row) -> str:
    return digest(
        [
            row[key]
            for key in (
                "id",
                "title",
                "turns",
                "claims",
                "decisions",
                "summary",
                "version",
                "signed_at",
                "model",
                "signed_by",
            )
        ]
    )


def archive(db: sqlite3.Connection, cid: str) -> None:
    note = dict(db.execute("SELECT * FROM notes WHERE id=?", (cid,)).fetchone())
    db.execute(
        "INSERT INTO revisions VALUES(?,?,?,?)",
        (cid, note["version"], encode(note), utc()),
    )


def initialise(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with transaction(path) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS migrations (name TEXT PRIMARY KEY, digest TEXT NOT NULL)"
        )
        for migration in sorted(MIGRATIONS.glob("*.sql")):
            sql = migration.read_text(encoding="utf-8")
            prior = db.execute(
                "SELECT digest FROM migrations WHERE name=?", (migration.name,)
            ).fetchone()
            if prior:
                if prior[0] != digest(sql):
                    raise RuntimeError(f"Migration changed: {migration.name}")
                continue
            # executescript implicitly commits. Complete statements keep the entire migration atomic.
            statement = ""
            for line in sql.splitlines(keepends=True):
                statement += line
                if sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""
            if statement.strip():
                raise RuntimeError(f"Incomplete SQL in {migration.name}")
            db.execute("INSERT INTO migrations VALUES(?,?)", (migration.name, digest(sql)))
        if not db.execute("SELECT 1 FROM identities").fetchone():
            seed(db)


def seed(db: sqlite3.Connection) -> None:
    from services.verification import cases

    bank = cases()
    db.executemany("INSERT INTO identities(role) VALUES(?)", [(role,) for role in ROLES])
    db.executemany("INSERT INTO settings VALUES(?,1)", [("consent",), ("assistance",)])
    for cid in ("C05", "C06", "C07", "C03"):
        case = bank[cid]
        turns = [
            ("Clinic" if who == "D" else "Patient") + ": " + line
            for who, line in case["turns"]
        ]
        claims = [item["text"] for item in case["claims"]]
        summary = []
        decisions = []
        signed = cid == "C03"
        if signed:
            # One explicit, curated historical training record, with the invented purpose removed.
            summary = claims.copy()
            summary[1] = "The patient requested a copy for personal records."
            decisions = [
                {
                    "claim_id": i,
                    "action": "edit" if i == 2 else "keep",
                    "text": t if i == 2 else "",
                    "confirmed": True,
                }
                for i, t in enumerate(summary, 1)
            ]
        values = {
            "id": cid,
            "title": case["name"],
            "state": "signed" if signed else "draft",
            "version": 1,
            "turns": encode(turns),
            "claims": encode(claims),
            "decisions": encode(decisions),
            "summary": encode(summary),
            "signed_at": utc() if signed else None,
            "signed_by": "clinician" if signed else None,
            "model": MODEL,
        }
        values["signature"] = snapshot_hash(values) if signed else None
        db.execute(
            """INSERT INTO notes(id,title,state,version,turns,claims,decisions,summary,
                    signed_at,signed_by,model,signature) VALUES(:id,:title,:state,:version,:turns,
                    :claims,:decisions,:summary,:signed_at,:signed_by,:model,:signature)""",
            values,
        )
        archive(db, cid)
    # Fictional index values carry no medical meaning.
    db.execute(
        "INSERT INTO results VALUES('R01','Sample index A','ordered',1,'82','demo units','20–70',1,0)"
    )
    db.execute(
        "INSERT INTO results VALUES('R02','Sample index B','released',1,'46','demo units','20–70',0,0)"
    )
    for rid, states in [
        ("R01", ["ordered"]),
        ("R02", ["ordered", "received", "verified", "released"]),
    ]:
        for state in states:
            db.execute(
                "INSERT INTO result_events(result_id,status,actor,at) VALUES(?,?,'fixture',?)",
                (rid, state, utc()),
            )
    record(db, "fixture", "workspace.initialised", "synthetic-v1")
