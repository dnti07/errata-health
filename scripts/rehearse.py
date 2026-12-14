"""A bounded read and conflict rehearsal against a disposable ASGI application."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient

from backend.app.main import create_app


def run():
    with TemporaryDirectory() as tmp:
        app = create_app(Path(tmp) / "local.db", True)

        def worker(i):
            def check(r):
                r.raise_for_status()
                return r.json()

            samples = []
            with TestClient(app, base_url="http://testserver/api/v1/") as client:
                session = check(client.post("login", json={"role": "clinician"}))
                for _ in range(25):
                    start = perf_counter()
                    case = check(client.get("notes/C05"))
                    samples.append(1000 * (perf_counter() - start))
                    if case["id"] != "C05" or case["claims"][0]["sources"] != [3, 4]:
                        raise RuntimeError("Read lost the expected evidence.")
                write = client.put(
                    "notes/C05",
                    headers={"x-csrf-token": session["csrf"]},
                    json={"version": 1, "decisions": [{"claim_id": i + 1, "action": "flag"}]},
                )
            return samples, write.status_code

        with ThreadPoolExecutor(max_workers=4) as pool:
            tasks = list(pool.map(worker, range(4)))
        durations = sorted(t for batch, _ in tasks for t in batch)
        codes = sorted(status for _, status in tasks)
        if codes != [200, 409, 409, 409]:
            raise RuntimeError("Conflict protocol failed.")
        return {
            "scope": "in-process TestClient, 4 local sessions",
            "reads": len(durations),
            "median_ms": round(median(durations), 2),
            "p95_ms": round(durations[94], 2),
            "write_status": codes,
        }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
