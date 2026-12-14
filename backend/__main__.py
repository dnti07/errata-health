"""Run from the project root with python -m backend."""

import argparse
import os
from getpass import getpass
from pathlib import Path

import uvicorn

from .app.auth import set_password
from .app.database import ROLES, initialise, transaction
from .app.main import create_app


def main():
    parser = argparse.ArgumentParser(
        description="Errata Health · local synthetic research workspace"
    )
    parser.add_argument(
        "--db", type=Path, default=Path(os.getenv("ERRATA_DB", "local/errata.db"))
    )
    parser.add_argument("--port", type=int, default=int(os.getenv("ERRATA_PORT", "8000")))
    parser.add_argument("--set-password", choices=ROLES)
    parser.add_argument(
        "--locked", action="store_true", help="Require provisioned role passphrases."
    )
    args = parser.parse_args()
    if args.set_password:
        first = getpass("New local passphrase, at least 14 characters: ")
        if first != getpass("Repeat passphrase: "):
            parser.error("Passphrases differ.")
        initialise(args.db)
        try:
            with transaction(args.db) as db:
                set_password(db, args.set_password, first)
        except ValueError as error:
            parser.error(str(error))
        print("Role provisioned. Start with --locked.")
        return
    demo = not args.locked and os.getenv("ERRATA_DEMO", "1") == "1"
    print("Synthetic records only. Mode:", "role picker" if demo else "local passphrases")
    uvicorn.run(
        create_app(args.db, demo),
        host="127.0.0.1",
        port=args.port,
        access_log=False,
        proxy_headers=False,
    )


if __name__ == "__main__":
    main()
