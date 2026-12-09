#!/usr/bin/env python3
"""Search theses.fr for doctoral theses at a French institution in a discipline.

Evidence that a French institution awards a CS doctorate (and through which
doctoral school, and whether faculty direct theses alone). Prints up to 12
matches plus a total count over the 500 most recent search results.

Usage:
    python3 util/theses-fr-search.py QUERY ETABLISSEMENT_SUBSTR DISCIPLINE_SUBSTR
Example:
    python3 util/theses-fr-search.py "informatique tours" tours informatique
"""
import json
import subprocess
import sys
import urllib.parse

SHOW = 12


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    query, etab, disc = sys.argv[1], sys.argv[2].lower(), sys.argv[3].lower()
    hits = 0
    for start in range(0, 500, 100):
        url = "https://theses.fr/api/v1/theses/recherche/?" + urllib.parse.urlencode(
            {"q": query, "debut": start, "nombre": 100, "tri": "dateDesc"})
        out = subprocess.run(["curl", "-sS", "--max-time", "60", url],
                             capture_output=True, text=True, check=True).stdout
        theses = json.loads(out).get("theses", [])
        if not theses:
            break
        for t in theses:
            where = str(t.get("etabSoutenanceN") or "")
            discipline = t.get("discipline") or ""
            if etab not in where.lower() or disc not in discipline.lower():
                continue
            hits += 1
            if hits <= SHOW:
                eds = ", ".join(e.get("nom", "") for e in t.get("ecolesDoctorale") or [])
                dirs = ", ".join(f"{d.get('prenom')} {d.get('nom')}" for d in t.get("directeurs") or [])
                print(f"- {t.get('dateSoutenance') or t.get('status')} | {discipline} | {where} | "
                      f"ED: {eds} | dir: {dirs} | https://theses.fr/{t.get('id')} | "
                      f"{(t.get('titrePrincipal') or '')[:90]}")
    print(f"total matching: {hits}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
