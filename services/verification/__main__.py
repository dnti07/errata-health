"""Command line entry point. Outputs go to stdout, never to remote endpoints."""

import argparse
import json
from pathlib import Path

from .evaluation import records
from .legacy import cases, schedules
from .metrics import detailed
from .study import agreement, analyse, blank_packet, read_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthetic Errata research tools")
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("benchmark", "packet", "rows"):
        sub = commands.add_parser(name)
        sub.add_argument(
            "--cases", type=Path, help="A separate, fictional cases.txt bank"
        )
    commands.add_parser("schedules")
    compare = commands.add_parser("agreement")
    compare.add_argument("first", type=Path)
    compare.add_argument("second", type=Path)
    replay = commands.add_parser("replay")
    replay.add_argument("session", type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "agreement":
            result = agreement(read_json(args.first), read_json(args.second))
        elif args.cmd == "replay":
            result = analyse(read_json(args.session))
        else:
            bank = (
                cases(args.cases)
                if getattr(args, "cases", None) is not None
                else cases()
            )
            runner = {
                "packet": blank_packet,
                "benchmark": detailed,
                "rows": records,
                "schedules": schedules,
            }
            result = runner[args.cmd](bank)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
