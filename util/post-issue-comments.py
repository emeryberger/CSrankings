#!/usr/bin/env python3
"""Post drafted GitHub issue comments from a directory, optionally closing issues.

Each file DIR/<issue-number>.md is posted as a comment on that issue, with
the literal string {SHA} replaced by --sha (e.g. the commit that added an
institution). By default every issue is then closed as "completed";
use --keep-open and --not-planned to override per issue.

Draft the comments, review them, then run this once. Note that a pushed
commit message containing "closes #N" already closes #N; closing it again
just prints a harmless "already closed" warning.

Usage:
    python3 util/post-issue-comments.py DIR [--sha SHA] [--keep-open N,N] [--not-planned N,N] [--dry-run]
"""
import argparse
import pathlib
import subprocess
import sys


def split(s):
    return {x.strip().lstrip("#") for x in (s or "").split(",") if x.strip()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=pathlib.Path)
    ap.add_argument("--sha", default="", help="value substituted for {SHA}")
    ap.add_argument("--keep-open", default="", help="issues to comment on without closing")
    ap.add_argument("--not-planned", default="", help="issues to close as 'not planned'")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    keep_open, not_planned = split(args.keep_open), split(args.not_planned)

    drafts = sorted(args.dir.glob("*.md"))
    if not drafts:
        print(f"no *.md drafts in {args.dir}", file=sys.stderr)
        return 1
    for f in drafts:
        n = f.stem
        body = f.read_text(encoding="utf-8")
        if "{SHA}" in body and not args.sha:
            print(f"#{n}: contains {{SHA}} but --sha not given; skipping", file=sys.stderr)
            continue
        body = body.replace("{SHA}", args.sha)
        action = "comment" if n in keep_open else f"comment + close ({'not planned' if n in not_planned else 'completed'})"
        if args.dry_run:
            print(f"#{n}: would {action}")
            continue
        subprocess.run(["gh", "issue", "comment", n, "--body", body], check=True)
        if n not in keep_open:
            reason = "not planned" if n in not_planned else "completed"
            subprocess.run(["gh", "issue", "close", n, "--reason", reason], check=False)
        print(f"#{n}: {action}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
