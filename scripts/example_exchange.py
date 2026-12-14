"""Emit only the built-in synthetic C03 signing example. There is no upload path."""

import json
import tempfile
from pathlib import Path

from backend.app.database import initialise, transaction
from backend.app.records import get_note
from services.adapters import DocumentSink, ExampleDocumentReference, ReleasedText


def example(sink: DocumentSink):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "exercise.db"
        initialise(path)
        with transaction(path) as db:
            row = get_note(db, "C03")
            if row["state"] != "signed":
                raise ValueError("Draft withheld.")
            return sink.render(
                ReleasedText(
                    row["id"],
                    row["version"],
                    tuple(json.loads(row["summary"])),
                    row["signed_at"],
                )
            )


if __name__ == "__main__":
    print(json.dumps(example(ExampleDocumentReference()), indent=2))
