#!/usr/bin/env python3
"""Check whether titles have an English Wikipedia entry (following redirects).

Institutions must have an English Wikipedia entry to be added (see
INSTITUTIONS.md); the resolved title is also the preferred English name.

Usage:
    python3 util/wikipedia-check.py "University of Tours" "Yeshiva University" ...
"""
import json
import subprocess
import sys
import urllib.parse


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    for title in sys.argv[1:]:
        q = urllib.parse.urlencode({"action": "query", "titles": title, "redirects": 1,
                                    "prop": "extracts", "exintro": 1, "explaintext": 1,
                                    "format": "json"})
        out = subprocess.run(["curl", "-sS", "--max-time", "30", "-A", "csrankings-wiki-check/1.0",
                              f"https://en.wikipedia.org/w/api.php?{q}"],
                             capture_output=True, text=True, check=True).stdout
        for page in json.loads(out)["query"]["pages"].values():
            if "missing" in page:
                print(f"{title!r}: MISSING")
            else:
                print(f"{title!r} -> {page['title']!r}: {page.get('extract', '')[:300]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
