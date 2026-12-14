"""Copy a local training database without carrying active sign-ins into the copy."""

import argparse
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from backend.app.database import check_chain, record


def backup(source: Path, destination: Path):
    if not source.is_file():
        raise ValueError("Choose a local training database that exists.")
    fd = os.open(destination, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600)
    os.close(fd)
    try:
        with (
            closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src,
            closing(sqlite3.connect(destination)) as dst,
        ):
            dst.row_factory = sqlite3.Row
            src.backup(dst)
            if (
                dst.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
                or dst.execute("PRAGMA foreign_key_check").fetchone()
                or not check_chain(dst)
            ):
                raise ValueError("The training ledger could not be verified.")
            with dst:
                dst.execute("DELETE FROM sessions")
                record(dst, "operator", "copy.created", "sessions-cleared")
    except BaseException:
        destination.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    backup(args.source.resolve(), args.destination.resolve())
    print("Training database copied and checked. Keep the file private.")
