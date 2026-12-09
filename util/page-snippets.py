#!/usr/bin/env python3
"""Fetch web pages and print text snippets (or links) matching keywords.

Useful for verifying PhD programs, faculty pages, etc. without dumping whole
pages. Fetches with curl (system CA store), handles UTF-8/GB18030 pages, and
reports redirects.

Usage:
    python3 util/page-snippets.py "phd,doctor" URL [URL ...]       # text snippets
    python3 util/page-snippets.py "links:phd,博士" URL [URL ...]    # matching <a> links
    python3 util/page-snippets.py "" URL                           # first 3000 chars

Keywords are comma-separated and case-insensitive.
"""
import html
import re
import subprocess
import sys
import urllib.parse

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
MAX_PER_KEYWORD = 4


def fetch(url):
    p = subprocess.run(["curl", "-sSL", "--max-time", "40", "-A", UA, "-H", "Accept-Language: en,*",
                        "-w", "\n__FINAL__%{url_effective}", url],
                       capture_output=True, check=True)
    raw, _, final = p.stdout.rpartition(b"\n__FINAL__")
    for enc in ("utf-8", "gb18030", "latin-1"):
        try:
            return final.decode(), raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return final.decode(), raw.decode("utf-8", "replace")


def to_text(s):
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s))


def show_links(final, body, kws):
    seen = set()
    for m in re.finditer(r'(?is)<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', body):
        href, txt = m.group(1), to_text(m.group(2)).strip()
        if any(k in (href + " " + txt).lower() for k in kws) and href not in seen:
            seen.add(href)
            print(f"  {txt[:80]!r} -> {urllib.parse.urljoin(final, href)}")


def show_snippets(body, kws):
    text = to_text(body)
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", body)
    print("  TITLE:", to_text(title.group(1)).strip() if title else "-")
    if not kws:
        print(text[:3000])
        return
    low, seen, shown = text.lower(), set(), 0
    for kw in kws:
        per = 0
        for m in re.finditer(re.escape(kw), low):
            key = text[max(0, m.start() - 40):m.end() + 40]
            if key in seen:
                continue
            seen.add(key)
            print(f"  [{kw}] ...{text[max(0, m.start() - 150):m.end() + 150]}...")
            shown += 1
            per += 1
            if per >= MAX_PER_KEYWORD:
                break
    if not shown:
        print("  (no keyword hits)", text[:800])


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    spec = sys.argv[1]
    links = spec.startswith("links:")
    kws = [k.strip().lower() for k in spec.removeprefix("links:").split(",") if k.strip()]
    for url in sys.argv[2:]:
        print(f"\n===== {'LINKS ' if links else ''}{url}")
        try:
            final, body = fetch(url)
        except subprocess.CalledProcessError as e:
            print(f"  ERROR: curl exit {e.returncode}: {e.stderr.decode(errors='replace').strip()}")
            continue
        if final != url:
            print(f"  (redirected to {final})")
        if links:
            show_links(final, body, kws)
        else:
            show_snippets(body, kws)
    return 0


if __name__ == "__main__":
    sys.exit(main())
