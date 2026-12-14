"""Reproduce the Python checks. Add --browser for the compiled app and handout."""

import csv
import io
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from services.verification import cases
from services.verification.metrics import detailed


def run(*args):
    subprocess.run([sys.executable, "-m", *args], check=True)


def main():
    for path in [
        "services/verification/tests",
        "backend/tests",
        "tests/integration",
        "tests/security",
    ]:
        run("unittest", "discover", "-s", path, "-v")
    run("scripts.export_api", "--check")
    files = Path("docs/product")
    rows = json.loads((files / "catalogue.json").read_text(encoding="utf8"))
    table = list(
        csv.DictReader(io.StringIO((files / "catalogue.csv").read_text(encoding="utf-8-sig")))
    )
    if (
        table != rows
        or len({r["id"] for r in rows}) != len(rows)
        or any(not all(r.values()) for r in rows)
    ):
        raise SystemExit("Catalogue mismatch or missing field.")
    print("Catalogue", len(rows), dict(Counter(r["status"] for r in rows)))
    baseline = Path("services/verification/benchmarks/development.json")
    if detailed(cases()) != json.loads(baseline.read_text(encoding="utf8")):
        raise SystemExit(
            "Benchmark changed. Compare and document before updating the snapshot."
        )
    print("Benchmark and schema match.")
    if "--browser" in sys.argv:
        run("unittest", "discover", "-s", "tests/e2e", "-v")


if __name__ == "__main__":
    main()
