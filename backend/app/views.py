"""Explicit projections keep draft and operational metadata out of patient responses."""

import json
from sqlite3 import Connection

from services.verification import benchmark

from . import records, results
from .database import check_chain, record


def workspace(db: Connection, role: str) -> dict:
    record(db, role, "workspace.read", role)
    if role == "governance":
        return {
            "role": role,
            "assistance": bool(
                db.execute("SELECT enabled FROM settings WHERE key='assistance'").fetchone()[0]
            ),
            "audit": [
                dict(r)
                for r in db.execute(
                    "SELECT id,actor,action,target,at FROM audit ORDER BY id DESC LIMIT 160"
                )
            ],
            "integrity": check_chain(db),
            "benchmark": benchmark(),
        }
    data = {"role": role, "results": results.visible(db, role)}
    if role == "laboratory":
        return data
    data["requests"] = [
        dict(r)
        for r in db.execute(
            "SELECT id,case_id,claim_id,reason,reply FROM requests ORDER BY id DESC"
        )
    ]
    if role == "clinician":
        data["assistance"] = records.enabled(db)
        data["cases"] = [
            dict(r)
            for r in db.execute("SELECT id,title,state,version FROM notes ORDER BY state,id")
        ]
    else:
        data["consent"] = bool(
            db.execute("SELECT enabled FROM settings WHERE key='consent'").fetchone()[0]
        )
        data["notes"] = [
            {**dict(r), "summary": json.loads(r["summary"])}
            for r in db.execute(
                "SELECT id,title,state,version,signed_at,summary FROM notes WHERE state='signed' ORDER BY signed_at DESC"
            )
        ]
    return data
