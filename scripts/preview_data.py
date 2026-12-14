"""Prepare deterministic, synthetic fixture data for the in-memory HTML exercise."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.app.database import initialise, transaction
from backend.app.records import describe
from backend.app.results import visible
from services.verification import benchmark


def fixtures():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "demo.db"
        initialise(path)
        with transaction(path) as db:
            notes = [
                describe(row, True)
                for row in db.execute("SELECT * FROM notes ORDER BY state,id")
            ]
            reports = visible(db, "laboratory")
            for report in reports:
                for event in report["events"]:
                    event["at"] = "2026-12-14T03:00:00.000Z"
            for note in notes:
                if note["signed_at"]:
                    note["signed_at"] = "2026-12-14T03:00:00.000Z"
            return {"notes": notes, "reports": reports, "benchmark": benchmark()}


if __name__ == "__main__":
    print(json.dumps(fixtures(), ensure_ascii=True, sort_keys=True))
