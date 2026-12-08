#!/usr/bin/env python3
"""Build the field guide: data.json + CC-licensed Wikimedia Commons thumbnails with credits."""
import json, os, re, sys, time, urllib.parse, urllib.request, runpy

# usage: build_guide.py <regions/XX/guide.py> <www/guide dir>
E = runpy.run_path(sys.argv[1])["E"]
OUT = sys.argv[2] if len(sys.argv) > 2 else "/srv/www/guide"
IMG = OUT + "/img"
os.makedirs(IMG, exist_ok=True)
UA = {"User-Agent": "DoomsdayPi/2.0 (offline field guide; https://github.com/ufjt78/doomsday)"}

def get(url, binary=False):
    last = None
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                d = r.read()
                return d if binary else d.decode("utf-8", "replace")
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last

def strip(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h or "")).strip()

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def ok_license(name):
    n = (name or "").lower()
    return n.startswith("cc") or "public domain" in n or n.startswith("pd")

out, misses = [], []
prev = {}
try:
    prev = {r["id"]: r for r in json.load(open(OUT + "/data.json")) if "img" in r}
except Exception:
    pass
for title, name, sci, cat, flag, note in E:
    rec = {"id": slug(name), "name": name, "sci": sci, "cat": cat, "flag": flag, "note": note}
    if rec["id"] in prev and os.path.exists(os.path.join(OUT, prev[rec["id"]]["img"])):
        # Reuse the photo already downloaded, but always take the text from the current data.
        rec["img"], rec["credit"] = prev[rec["id"]]["img"], prev[rec["id"]].get("credit", "")
        out.append(rec); continue
    try:
        s = json.loads(get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_"))))
        th = (s.get("thumbnail") or {}).get("source", "")
        if "/wikipedia/commons/" not in th:
            raise RuntimeError("no commons thumbnail")
        m = re.search(r"/thumb/\w/\w\w/([^/]+)/\d+px-", th)
        fname = urllib.parse.unquote(m.group(1))
        api = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo"
               "&iiprop=extmetadata&titles=" + urllib.parse.quote("File:" + fname))
        pages = json.loads(get(api))["query"]["pages"]
        meta = next(iter(pages.values()))["imageinfo"][0]["extmetadata"]
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if not ok_license(lic):
            raise RuntimeError("license " + lic)
        artist = strip(meta.get("Artist", {}).get("value", "")) or "Unknown"
        ext = os.path.splitext(fname)[1].lower() or ".jpg"
        if ext not in (".jpg", ".jpeg", ".png", ".webp"):
            ext = ".jpg"
        img500 = re.sub(r"/\d+px-", "/500px-", th)
        try:
            data = get(img500, True)
        except Exception:
            data = get(th, True)
        path = IMG + "/" + rec["id"] + ext
        open(path, "wb").write(data)
        rec["img"] = "img/" + rec["id"] + ext
        rec["credit"] = "Photo: %s, %s, via Wikimedia Commons" % (artist[:80], lic)
    except Exception as e:
        misses.append((title, str(e)[:80]))
    out.append(rec)
    time.sleep(3)

json.dump(out, open(OUT + "/data.json", "w"), indent=1)
print("entries", len(out), "with photo", sum(1 for r in out if "img" in r))
for m in misses:
    print("NOPHOTO", m)
print("GUIDE_BUILD_DONE")
