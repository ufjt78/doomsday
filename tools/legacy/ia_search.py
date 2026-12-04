#!/usr/bin/env python3
"""Search archive.org by title; print identifier, title, year, and PDF files with sizes for top hits."""
import json
import sys
import urllib.parse
import urllib.request


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "doomsday-builder/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def search(q, rows=4):
    params = urllib.parse.urlencode(
        [("q", q), ("fl[]", "identifier"), ("fl[]", "title"), ("fl[]", "year"), ("rows", rows), ("output", "json")]
    )
    return get("https://archive.org/advancedsearch.php?" + params)["response"]["docs"]


def pdfs(ident):
    try:
        files = get("https://archive.org/metadata/" + ident).get("files", [])
    except Exception as e:
        return ["meta error %s" % e]
    out = []
    for f in files:
        n = f.get("name", "")
        if n.lower().endswith(".pdf"):
            out.append("%s (%.1f MB)" % (n, int(f.get("size", 0)) / 1e6))
    return out[:3]


if __name__ == "__main__":
    for q in sys.argv[1:]:
        print("== query:", q)
        try:
            for d in search(q):
                print("  %s | %s | %s" % (d.get("identifier"), d.get("title"), d.get("year")))
                for p in pdfs(d["identifier"]):
                    print("      ", p)
        except Exception as e:
            print("  error:", e)
