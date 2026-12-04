#!/usr/bin/env python3
"""Download reference PDFs (Army manuals, electronics texts, power, food) from archive.org into /srv/www/ref."""
import json, os, re, sys, time, urllib.parse, urllib.request

DEST = "/srv/www/ref"
UA = {"User-Agent": "doomsday-builder/1.0"}

ARMY_CREDIT = "US Army publication (US Government work, public domain)"
ITEMS = [
    ("army", "fm-3-05.70-survival-2002", "FM 3-05.70 Survival (2002)", ARMY_CREDIT),
    ("army", "fm-4-25-11-first-aid-c-1-2004", "FM 4-25.11 First Aid (2004)", ARMY_CREDIT),
    ("army", "FM21-10_2000", "FM 21-10 Field Hygiene and Sanitation (2000)", ARMY_CREDIT),
    ("army", "fm-3-25.26-map-reading-and-land-navigation", "FM 3-25.26 Map Reading and Land Navigation", ARMY_CREDIT),
    ("army", "ST_31-91B_Special_Forces_Medical_Handbook", "ST 31-91B Special Forces Medical Handbook", ARMY_CREDIT),
    ("electronics", "tony-kuphaldt-lessons-in-electric-circuits-volume-1-of-6-dc-dc", "Lessons in Electric Circuits, Vol 1: DC", "Tony R. Kuphaldt, freely licensed"),
    ("electronics", "tony-kuphaldt-lessons-in-electric-circuits-volume-2-of-6-ac-ac", "Lessons in Electric Circuits, Vol 2: AC", "Tony R. Kuphaldt, freely licensed"),
    ("electronics", "tony-kuphaldt-lessons-in-electric-circuits-volume-3-of-6-semiconductors-semi", "Lessons in Electric Circuits, Vol 3: Semiconductors", "Tony R. Kuphaldt, freely licensed"),
    ("electronics", "tony-kuphaldt-lessons-in-electric-circuits-volume-4-of-6-digital-digi", "Lessons in Electric Circuits, Vol 4: Digital", "Tony R. Kuphaldt, freely licensed"),
    ("electronics", "tony-kuphaldt-lessons-in-electric-circuits-volume-5-of-6-reference-ref", "Lessons in Electric Circuits, Vol 5: Reference", "Tony R. Kuphaldt, freely licensed"),
    ("electronics", "tony-kuphaldt-lessons-in-electric-circuits-volume-6-of-6-experiments-exp", "Lessons in Electric Circuits, Vol 6: Experiments", "Tony R. Kuphaldt, freely licensed"),
    ("electronics", "FM55-506-1", "FM 55-506-1 Basic Electricity (Army, 1977)", ARMY_CREDIT),
    ("power", "NASA_NTRS_Archive_19830015360", "Array Structure Design Handbook for Stand-Alone Photovoltaic Applications (NASA, 1983)", "NASA technical report (US Government work)"),
    ("power", "NASA_NTRS_Archive_19830016770", "DOE and AID Stand-Alone Photovoltaic Activities (NASA, 1983)", "NASA technical report (US Government work)"),
    ("food", "usda-guide-home-canning", "USDA Complete Guide to Home Canning (2015)", "USDA (US Government work, public domain)"),
]


def getjson(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def discover_neets():
    params = urllib.parse.urlencode([("q", "title:(neets) AND mediatype:texts"), ("fl[]", "identifier"),
                                     ("fl[]", "title"), ("rows", 60), ("output", "json")])
    out = []
    for d in getjson("https://archive.org/advancedsearch.php?" + params)["response"]["docs"]:
        ident, title = d.get("identifier", ""), d.get("title", "")
        if "neets" not in ident.lower() or "anonymous" in ident.lower():
            continue
        t = re.sub(r"[^\x20-\x7e]+", "-", title).strip(" -")
        out.append(("electronics", ident, t, "US Navy training series (US Government work, public domain)"))
    return out


def best_pdf(ident):
    files = getjson("https://archive.org/metadata/" + ident).get("files", [])
    pdfs = [f for f in files if f.get("name", "").lower().endswith(".pdf") and not f["name"].lower().endswith("_text.pdf")]
    pdfs.sort(key=lambda f: f.get("source") != "original")
    return pdfs[0] if pdfs else None


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:90]


def download(url, path):
    tmp = path + ".part"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r, open(tmp, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            os.replace(tmp, path)
            return True
        except Exception as e:
            print("  retry", attempt + 1, e, flush=True)
            time.sleep(5)
    return False


def main():
    items = list(ITEMS)
    try:
        items += discover_neets()
    except Exception as e:
        print("NEETS discovery failed:", e, flush=True)
    manifest = []
    for cat, ident, title, credit in items:
        os.makedirs(os.path.join(DEST, cat), exist_ok=True)
        try:
            f = best_pdf(ident)
            if not f:
                print("NO PDF", ident, flush=True)
                continue
            fn = slug(title) + ".pdf"
            path = os.path.join(DEST, cat, fn)
            if not os.path.exists(path):
                url = "https://archive.org/download/%s/%s" % (ident, urllib.parse.quote(f["name"]))
                print("GET", title, "(%.1f MB)" % (int(f.get("size", 0)) / 1e6), flush=True)
                if not download(url, path):
                    print("FAIL", title, flush=True)
                    continue
            manifest.append(dict(cat=cat, title=title, file="%s/%s" % (cat, fn), mb=round(os.path.getsize(path) / 1e6, 1),
                                 credit=credit, source="https://archive.org/details/" + ident))
        except Exception as e:
            print("ERROR", ident, e, flush=True)
    with open(os.path.join(DEST, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    print("PDFS_FINISHED", len(manifest), "files", flush=True)


main()
