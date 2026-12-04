#!/usr/bin/env python3
"""Generate content/manifest.json from a working reference Doomsday (run on that Pi).

Sources of truth it reads:
  /srv/kiwix/zim/*.zim(.meta4)   ZIMs (the .meta4 files hold the official url, size and sha256)
  /srv/www/ref/manifest.json     manuals (PDFs from archive.org; exact file resolved by size)
  /srv/www/garden/pdf, local/pdf UF/IFAS and Seminole County PDFs
  /srv/www/audio/books.json      LibriVox audiobooks
  /srv/www/map/florida.pmtiles   offline map

Anything it cannot give a download url for is written with a "how" note instead of a guess.
"""
import hashlib, json, os, re, sys, urllib.parse, urllib.request

ROOT = "/srv"
OUT = sys.argv[1] if len(sys.argv) > 1 else "manifest.json"
UA = {"User-Agent": "Mozilla/5.0 (Doomsday offline kit builder)"}
LITE_MAX = 2_500_000_000  # ZIMs up to 2.5 GB are "lite" (fits a 32 GB card); bigger ones are "full" only
items, notes = [], []


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def add(**kw):
    items.append({k: v for k, v in kw.items() if v is not None})


# ---- ZIMs -------------------------------------------------------------------
zdir = ROOT + "/kiwix/zim"
for name in sorted(os.listdir(zdir)):
    if not name.endswith(".zim"):
        continue
    path = os.path.join(zdir, name)
    size = os.path.getsize(path)
    url = sha = None
    m4 = path + ".meta4"
    if os.path.exists(m4):
        t = open(m4, encoding="utf-8", errors="replace").read()
        o = re.search(r"<origin[^>]*>([^<]+)</origin>", t)
        h = re.search(r'<hash type="sha-256">([0-9a-f]{64})</hash>', t)
        s = re.search(r"<size>(\d+)</size>", t)
        if o:
            url = re.sub(r"\.meta4$", "", o.group(1).strip()).replace("://lb.download.kiwix.org", "://download.kiwix.org")
        sha = h.group(1) if h else None
        if s:
            size = int(s.group(1))
    if not url:
        notes.append("zim without meta4: " + name)
    add(kind="zim", dest="kiwix/zim/" + name, bytes=size, sha256=sha, url=url,
        tier="lite" if size <= LITE_MAX else "full",
        how=None if url else "see tools/legacy/fetch_zims*.py and tools/legacy/kiwix_catalog.py")

# ---- manuals (archive.org) --------------------------------------------------
refm = json.load(open(ROOT + "/www/ref/manifest.json"))
ia_cache = {}


def ia_files(ident):
    if ident not in ia_cache:
        try:
            with urllib.request.urlopen(urllib.request.Request("https://archive.org/metadata/" + ident, headers=UA), timeout=60) as r:
                ia_cache[ident] = json.load(r).get("files", [])
        except Exception as e:  # network or missing item
            notes.append("archive.org lookup failed for %s: %s" % (ident, e))
            ia_cache[ident] = []
    return ia_cache[ident]


for e in refm:
    rel = "www/ref/" + e["file"]
    path = ROOT + "/" + rel
    if not os.path.exists(path):
        notes.append("missing on disk: " + rel)
        continue
    size = os.path.getsize(path)
    ident = (e.get("source") or "").rstrip("/").split("/details/")[-1]
    url = None
    if "archive.org/details/" in (e.get("source") or ""):
        for f in ia_files(ident):
            if int(f.get("size", 0) or 0) == size and f["name"].lower().endswith(".pdf"):
                url = "https://archive.org/download/%s/%s" % (ident, urllib.parse.quote(f["name"]))
                break
    if not url:
        notes.append("no exact archive.org file match for " + rel)
    add(kind="pdf", dest=rel, bytes=size, sha256=sha256_of(path), url=url, tier="lite", mutable=True,
        title=e.get("title"), credit=e.get("credit"), source=e.get("source"),
        how=None if url else "search archive.org for: " + (e.get("title") or e["file"]))

# ---- gardening and county PDFs ----------------------------------------------
for fn in sorted(os.listdir(ROOT + "/www/garden/pdf")):
    p = ROOT + "/www/garden/pdf/" + fn
    ident = fn[:-4]
    add(kind="pdf", dest="www/garden/pdf/" + fn, bytes=os.path.getsize(p), sha256=sha256_of(p),
        url="https://edis.ifas.ufl.edu/publication/%s/pdf" % ident, tier="lite", mutable=True,
        credit="UF/IFAS Extension (EDIS); reuse with credit, recent items CC BY-NC-ND 4.0")
local_urls = dict(re.findall(r'^get (\S+) "([^"]+)"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "legacy", "fetch_local.sh")).read(), re.M))
for fn in sorted(os.listdir(ROOT + "/www/local/pdf")):
    p = ROOT + "/www/local/pdf/" + fn
    add(kind="pdf", dest="www/local/pdf/" + fn, bytes=os.path.getsize(p), sha256=sha256_of(p),
        url=local_urls.get(fn), tier="lite", mutable=True, credit="Seminole County, Florida",
        how=None if local_urls.get(fn) else "see tools/legacy/fetch_local.sh")

# ---- audiobooks -------------------------------------------------------------
books = json.load(open(ROOT + "/www/audio/books.json"))
for b in books:
    for t in b.get("tracks", []):
        p = "%s/www/audio/%s/%s" % (ROOT, b["id"], t["file"])
        if not os.path.exists(p):
            notes.append("missing audio file: " + p)
            continue
        add(kind="audio", dest="www/audio/%s/%s" % (b["id"], t["file"]), bytes=os.path.getsize(p),
            url="https://archive.org/download/%s/%s" % (b["id"], urllib.parse.quote(t["file"])),
            tier="full", mutable=True, credit="LibriVox (public domain recording) via archive.org")

# ---- map --------------------------------------------------------------------
mp = ROOT + "/www/map/florida.pmtiles"
if os.path.exists(mp):
    add(kind="pmtiles", dest="www/map/florida.pmtiles", bytes=os.path.getsize(mp), sha256=sha256_of(mp), tier="lite",
        credit="Protomaps basemap, data (c) OpenStreetMap contributors, ODbL",
        how="pmtiles extract https://build.protomaps.com/<YYYYMMDD>.pmtiles florida.pmtiles --bbox=-87.7,24.3,-79.8,31.1 --maxzoom=14 (reference build 20261130; Protomaps keeps only recent builds, so keep a copy of this file)")

json.dump({"generated_from": "reference Pi", "items": items}, open(OUT, "w"), indent=1)
by = {}
for i in items:
    k = (i["kind"], i.get("tier"))
    by[k] = by.get(k, [0, 0])
    by[k][0] += 1
    by[k][1] += i.get("bytes", 0)
for k, (n, b) in sorted(by.items(), key=str):
    print("%-8s %-5s %4d items %8.2f GB" % (k[0], k[1], n, b / 1e9))
print("without url:", sum(1 for i in items if not i.get("url")))
for n in notes:
    print("NOTE:", n)
