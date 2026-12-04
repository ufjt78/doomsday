#!/usr/bin/env python3
"""Query the Kiwix OPDS catalog: name, flavour, size (GB), date, download path."""
import re
import sys
import urllib.parse
import urllib.request

BASE = "https://library.kiwix.org/catalog/v2/entries"


def search(q, lang="eng", count=60):
    params = {"q": q, "lang": lang, "count": count}
    url = BASE + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def parse(xml):
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        g = lambda t: (re.search(r"<%s>(.*?)</%s>" % (t, t), e, re.S) or [None, ""])[1] if re.search(r"<%s>" % t, e) else ""
        size = None
        href = ""
        for m in re.finditer(r"<link\b([^>]*)/?>", e):
            a = m.group(1)
            if "application/x-zim" in a:
                ln = re.search(r'length="(\d+)"', a)
                hr = re.search(r'href="([^"]+)"', a)
                if ln:
                    size = int(ln.group(1))
                if hr:
                    href = hr.group(1)
        out.append(dict(name=g("name"), title=g("title"), flavour=g("flavour"), size=size, date=g("updated")[:10], href=href))
    return out


if __name__ == "__main__":
    want = [a for a in sys.argv[1:]]
    for q in want:
        print("== query:", q)
        for d in parse(search(q)):
            gb = "%.2f" % (d["size"] / 1e9) if d["size"] else "?"
            print("  %-40s %-8s %7s GB %s | %s | %s" % (d["name"], d["flavour"] or "-", gb, d["date"], d["title"][:34], d["href"].replace("https://library.kiwix.org", "").replace(".meta4", "")))
