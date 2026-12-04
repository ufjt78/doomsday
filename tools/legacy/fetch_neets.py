#!/usr/bin/env python3
"""Replace the partial NEETS set with modules 1-24 and swap in the text-searchable ST 31-91B."""
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, "/home/ufjt78/build")
import fetch_pdfs_lib as L  # noqa: E402

DEST = "/srv/www/ref"
MF = DEST + "/manifest.json"
CREDIT = "US Navy training series (US Government work, public domain)"

manifest = json.load(open(MF))
keep = []
for m in manifest:
    if "neets" in m["title"].lower() or "navy electricity" in m["title"].lower():
        try:
            os.remove(os.path.join(DEST, m["file"]))
        except OSError:
            pass
        continue
    keep.append(m)
manifest = keep

for n in range(1, 25):
    ident = "NEETSModule%02d" % n
    try:
        meta = L.getjson("https://archive.org/metadata/" + ident)
        files = [f for f in meta.get("files", []) if f.get("name", "").lower().endswith(".pdf")
                 and not f["name"].lower().endswith("_text.pdf")]
        if not files:
            print("NO PDF", ident, flush=True)
            continue
        raw = meta.get("metadata", {}).get("title", "")
        t = re.sub(r"[^\x20-\x7e]+", " ", raw if isinstance(raw, str) else "")
        m = re.search(r"Module\s*(\d+)\s*:?\s*(.*)$", t)
        title = "NEETS Module %d: %s" % (n, m.group(2).strip().title() if m and m.group(2).strip() else "")
        title = title.rstrip(": ")
        path = os.path.join(DEST, "electronics", "neets-module-%02d.pdf" % n)
        url = "https://archive.org/download/%s/%s" % (ident, urllib.parse.quote(files[0]["name"]))
        if not os.path.exists(path):
            print("GET", title, flush=True)
            if not L.download(url, path):
                print("FAIL", ident, flush=True)
                continue
        manifest.append(dict(cat="electronics", title=title, file="electronics/neets-module-%02d.pdf" % n,
                             mb=round(os.path.getsize(path) / 1e6, 1), credit=CREDIT,
                             source="https://archive.org/details/" + ident))
    except Exception as e:
        print("ERROR", ident, e, flush=True)

# text-searchable Special Forces medical handbook
ident = "ST_31-91B_Special_Forces_Medical_Handbook"
path = os.path.join(DEST, "army", "st-31-91b-special-forces-medical-handbook.pdf")
tmp = path + ".new"
if L.download("https://archive.org/download/%s/%s_text.pdf" % (ident, ident), tmp):
    os.replace(tmp, path)
    for m in manifest:
        if m["file"].endswith("st-31-91b-special-forces-medical-handbook.pdf"):
            m["mb"] = round(os.path.getsize(path) / 1e6, 1)
    print("ST 31-91B text version in place", flush=True)

with open(MF, "w") as fh:
    json.dump(manifest, fh, indent=1)
print("NEETS_FINISHED", len(manifest), "manifest entries", flush=True)
