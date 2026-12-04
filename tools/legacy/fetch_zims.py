#!/usr/bin/env python3
"""Resolve exact ZIMs via the Kiwix OPDS catalog and download them with aria2c (meta4 = checksum verified, resumable)."""
import subprocess, sys
sys.path.insert(0, "/home/ufjt78/build")
import kiwix_catalog as k

# (search query, exact catalog name, flavour or "")  -- ordered by priority
WANT = [
    ("mdwiki", "mdwiki_en_all", "maxi"),
    ("ready.gov", "ready.gov_en_all", ""),
    ("post disaster", "zimgit-post-disaster_en", ""),
    ("medicine", "zimgit-medicine_en", ""),
    ("water", "zimgit-water_en", ""),
    ("knots", "zimgit-knots_en", ""),
    ("medicine", "irp.fas.org_en_military-medicine", ""),
    ("medicine", "nhs.uk_en_medicines", ""),
    ("amateur radio", "ham.stackexchange.com_en_all", ""),
    ("gardening", "gardening.stackexchange.com_en_all", ""),
    ("DIY", "diy.stackexchange.com_en_all", ""),
    ("ifixit", "ifixit_en_all", ""),
    ("self reliance", "lrnselfreliance_en_all", ""),
    ("wikibooks", "wikibooks_en_all", "maxi"),
    ("Project Gutenberg", "gutenberg_en_lcc-r", ""),
    ("Project Gutenberg", "gutenberg_en_lcc-s", ""),
    ("Wikipedia", "wikipedia_en_top1m", "maxi"),
]
DEST = "/srv/kiwix/zim"

for q, name, fl in WANT:
    hit = None
    for d in k.parse(k.search(q, count=100)):
        if d["name"] == name and (d["flavour"] or "") == fl:
            if hit is None or d["date"] > hit["date"]:
                hit = d
    if not hit:
        print("MISSING", name, fl, flush=True)
        continue
    print("GET", name, fl, "%.2f GB" % (hit["size"] / 1e9), hit["href"], flush=True)
    r = subprocess.run(["aria2c", "-c", "-x4", "-s4", "--console-log-level=warn",
                        "--summary-interval=120", "--check-integrity=true",
                        "-d", DEST, hit["href"]])
    print("DONE" if r.returncode == 0 else "FAIL(%d)" % r.returncode, name, flush=True)
print("FETCH_ALL_FINISHED", flush=True)
