#!/usr/bin/env python3
"""Second ZIM batch: learning content (about 6 GB)."""
import subprocess, sys
sys.path.insert(0, "/home/ufjt78/build")
import kiwix_catalog as k

WANT = [
    ("phet", "phet_en_all", ""),
    ("wiktionary", "wiktionary_en-simple_all", "nopic"),
    ("math", "planetmath.org_en_all", ""),
    ("math", "artofproblemsolving_en_all", "maxi"),
    ("science", "science-in-the-bath_en_all", ""),
    ("educational", "ncase.me_en_all", ""),
    ("Simple English", "wikipedia_en-simple_all", "maxi"),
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
    print("GET", name, fl, "%.2f GB" % (hit["size"] / 1e9), flush=True)
    r = subprocess.run(["aria2c", "-c", "-x4", "-s4", "--console-log-level=warn",
                        "--summary-interval=120", "--check-integrity=true",
                        "-d", DEST, hit["href"]])
    print("DONE" if r.returncode == 0 else "FAIL(%d)" % r.returncode, name, flush=True)
print("FETCH2_FINISHED", flush=True)
