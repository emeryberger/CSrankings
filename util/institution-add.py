#!/usr/bin/env python3
"""Insert rows into institutions.csv at their sorted position.

Validates each row (name <= 37 chars, valid region, ISO country code in
countries.csv, no duplicate name), inserts it in byte-wise sorted order
(the order institutions.csv uses), and preserves the file's CRLF line
endings. No other lines are touched, so the diff is exactly the new rows.

Usage:
    python3 util/institution-add.py [--dry-run] "Name,region,cc,https://homepage/" ...
"""
import argparse
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INSTITUTIONS = ROOT / "institutions.csv"
COUNTRIES = ROOT / "countries.csv"
REGIONS = {"northamerica", "southamerica", "europe", "asia", "australasia", "africa"}
MAX_NAME = len("Univ. of Illinois at Urbana-Champaign")  # 37


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rows", nargs="+", help='CSV row: "institution,region,countryabbrv,homepage"')
    ap.add_argument("--dry-run", action="store_true", help="show insertion points without writing")
    args = ap.parse_args()

    with open(INSTITUTIONS, encoding="utf-8", newline="") as f:
        lines = f.read().splitlines(keepends=True)
    eol = "\r\n" if lines[0].endswith("\r\n") else "\n"
    names = [next(csv.reader([l]))[0] for l in lines[1:]]
    with open(COUNTRIES, encoding="utf-8") as f:
        countries = {r["alpha_2"].lower() for r in csv.DictReader(f) if r.get("alpha_2")}

    errors = []
    for row in args.rows:
        fields = next(csv.reader([row]))
        if len(fields) != 4:
            errors.append(f"{row!r}: expected 4 fields, got {len(fields)}")
            continue
        name, region, cc, _home = fields
        if len(name) > MAX_NAME:
            errors.append(f"{name!r}: {len(name)} chars (max {MAX_NAME}); abbreviate")
        if region not in REGIONS:
            errors.append(f"{name!r}: invalid region {region!r}")
        if cc not in countries:
            errors.append(f"{name!r}: unknown country code {cc!r}")
        if name.lower() in {n.lower() for n in names}:
            errors.append(f"{name!r}: already in institutions.csv")
            continue
        idx = 1
        while idx < len(lines) and names[idx - 1] < name:
            idx += 1
        lines.insert(idx, row + eol)
        names.insert(idx - 1, name)
        print(f"insert at line {idx + 1}:")
        for l in lines[max(1, idx - 1):idx + 2]:
            print("   ", l.rstrip())

    if errors:
        print("\nERRORS (nothing written):", *errors, sep="\n  ", file=sys.stderr)
        return 1
    if not args.dry_run:
        with open(INSTITUTIONS, "w", encoding="utf-8", newline="") as f:
            f.writelines(lines)
        print(f"wrote {INSTITUTIONS.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
