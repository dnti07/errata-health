"""Write or verify the schema using an isolated throwaway database."""

import json
import sys
import tempfile
from pathlib import Path

from backend.app.main import ROOT, create_app


def main():
    with tempfile.TemporaryDirectory() as tmp:
        spec = create_app(Path(tmp) / "schema.db", True).openapi()
    formatted = json.dumps(spec, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    path = ROOT / "docs" / "api" / "openapi.json"
    if "--check" in sys.argv:
        if path.read_text(encoding="utf-8") != formatted:
            raise SystemExit(
                "Run python -m scripts.export_api to refresh the API specification."
            )
    else:
        path.write_text(formatted, encoding="utf-8")


if __name__ == "__main__":
    main()
