"""Command line interface with stable JSON output and exit codes."""
import argparse
import json
import sys
from pathlib import Path

from . import __version__, check, loads


def render(report):
    yield (f"{report['draft']} [{report['card']}] {report['result']} "
           f"({report['errors']} errors, {report['reviews']} for review)")
    for issue in report["issues"]:
        where = (f"{issue['line']}:{issue['column']}" if issue["line"] else "document")
        rule = f" [{issue['rule']}]" if issue["rule"] else ""
        yield f"  {where} {issue['severity']} {issue['code']}{rule}  {issue['message']}"
        if issue["excerpt"] is not None:
            yield "    " + issue["excerpt"]


def _read(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check plain drafts against one JSON card.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--json", action="store_true", help="emit a JSON array of reports")
    parser.add_argument("card", help="UTF-8 JSON file")
    parser.add_argument("draft", nargs="+", help="one or more text files, or - for stdin")
    args = parser.parse_args(argv)
    try:
        if args.draft.count("-") > 1:
            raise ValueError("stdin can only be read once")
        card = loads(_read(args.card))
        reports = []
        for path in args.draft:
            text = sys.stdin.buffer.read().decode("utf-8-sig") if path == "-" else _read(path)
            reports.append(check(card, text, name=path))
    except (ValueError, OSError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        for report in reports:
            for line in render(report):
                print(line)
    if any(r["errors"] for r in reports):
        return 1
    return 3 if any(r["reviews"] for r in reports) else 0
