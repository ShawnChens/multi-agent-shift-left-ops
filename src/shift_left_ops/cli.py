"""Offline command interface. Exit 0 passes, 1 blocks, 2 indicates help or invalid input."""

import argparse
import json
from pathlib import Path
import sys

from .intent_gate import decide
from .privacy_guard import scan
from .readonly_guard import allowed
from .review_gate import approved


class Help(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        parser.print_help()
        parser.exit(2)


class Reference(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if hasattr(namespace, self.dest):
            parser.error("Duplicate reference")
        setattr(namespace, self.dest, values)


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, allow_abbrev=False, add_help=False, **kwargs)
        self.add_argument("-h", "--help", action=Help, nargs=0,
                          help="show help and exit with status 2")

    def error(self, message):
        self.exit(2, "Invalid arguments. See --help.\n")


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def main(argv=None):
    parser = Parser()
    commands = parser.add_subparsers(required=True, dest="command")
    intent = commands.add_parser("intent-check")
    intent.add_argument("ambiguity", type=int)
    intent.add_argument("impact", type=int)
    intent.add_argument("--confirmed", action="store_true")
    intent.add_argument("--reference", action=Reference, default=argparse.SUPPRESS)
    commands.add_parser("scan-privacy", help="Read UTF-8 text on standard input")
    url = commands.add_parser("check-readonly")
    url.add_argument("method")
    url.add_argument("url")
    url.add_argument("--allow", action="append", required=True)
    url.add_argument("--redirected", action="store_true")
    review = commands.add_parser("verify-review")
    review.add_argument("change", type=Path)
    review.add_argument("record", type=Path)
    args = parser.parse_args(argv)
    try:
        match args.command:
            case "intent-check":
                status = decide(args.ambiguity, args.impact,
                                confirmed=args.confirmed, reference=getattr(args, "reference", ""))
                print(status)
                return int(status not in ("allow", "state-assumption"))
            case "scan-privacy":
                hits = scan(sys.stdin.buffer.read().decode("utf-8"))
                print(", ".join(hits) or "clear")
                return int(bool(hits))
            case "check-readonly":
                passed = allowed(args.method, args.url, args.allow, redirected=args.redirected)
            case "verify-review":
                record = json.loads(args.record.read_text(encoding="utf-8"),
                                    object_pairs_hook=_unique)
                passed = approved(args.change.read_bytes(), record)
    except (ValueError, OSError, RecursionError):
        print("Invalid input", file=sys.stderr)
        return 2
    print("allow" if passed else "block")
    return int(not passed)


if __name__ == "__main__":
    sys.exit(main())
