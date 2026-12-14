"""Administrative handoffs for explicit synthetic fixtures. No medical thresholds."""

from sqlite3 import Connection

from fastapi import HTTPException

from .database import record, utc
from .schemas import Step, Version

NEXT = {"ordered": "received", "received": "verified", "verified": "released"}


def visible(db: Connection, role: str) -> list[dict]:
    output = []
    for row in db.execute("SELECT * FROM results ORDER BY id"):
        item = dict(row)
        item.update(urgent=bool(row["urgent"]), acknowledged=bool(row["acknowledged"]))
        item["events"] = [
            dict(e)
            for e in db.execute(
                "SELECT status,at FROM result_events WHERE result_id=? ORDER BY id",
                (row["id"],),
            )
        ]
        if role == "patient" and row["status"] != "released":
            item.update(value=None, unit="", reference="", urgent=False, acknowledged=False)
            item["events"] = [e for e in item["events"] if e["status"] != "acknowledged"]
        elif role == "clinician" and row["status"] not in ("verified", "released"):
            item.update(value=None, urgent=False)
        output.append(item)
    return output


def change(db: Connection, rid: str, payload: Version) -> dict:
    result = db.execute("SELECT * FROM results WHERE id=?", (rid,)).fetchone()
    if not result:
        raise HTTPException(404, "Unknown report.")
    if result["version"] != payload.version:
        raise HTTPException(409, "This report changed. Reload to see its current stage.")
    if isinstance(payload, Step):
        actor = "laboratory"
        stage = payload.target
        if NEXT.get(result["status"]) != stage:
            raise HTTPException(409, "Complete the current stage first.")
        if stage == "released" and result["urgent"] and not result["acknowledged"]:
            raise HTTPException(
                409,
                "The assigned clinician must acknowledge this training report first.",
            )
        db.execute("UPDATE results SET status=?, version=version+1 WHERE id=?", (stage, rid))
    else:
        actor = "clinician"
        stage = "acknowledged"
        if not result["urgent"] or result["status"] != "verified" or result["acknowledged"]:
            raise HTTPException(409, "No urgent verified report is awaiting acknowledgement.")
        db.execute("UPDATE results SET acknowledged=1,version=version+1 WHERE id=?", (rid,))
    db.execute(
        "INSERT INTO result_events(result_id,status,actor,at) VALUES(?,?,?,?)",
        (rid, stage, actor, utc()),
    )
    record(db, actor, "report." + stage, rid)
    return {"id": rid, "version": payload.version + 1}
