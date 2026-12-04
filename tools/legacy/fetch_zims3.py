#!/usr/bin/env python3
"""Third ZIM batch: electronics, repair, repurposing, recipes, off-grid, trades (about 11 GB), then optional Borden."""
import glob, os, shutil, subprocess, sys
sys.path.insert(0, "/home/ufjt78/build")
import kiwix_catalog as k

DEST = "/srv/kiwix/zim"
# (search query, exact catalog name, flavour)
WANT = [
    ("electronics", "electronics.stackexchange.com_en_all", ""),
    ("raspberry pi", "raspberrypi.stackexchange.com_en_all", ""),
    ("arduino", "arduino.stackexchange.com_en_all", ""),
    ("retrocomputing", "retrocomputing.stackexchange.com_en_all", ""),
    ("robotics", "robotics.stackexchange.com_en_all", ""),
    ("engineering", "engineering.stackexchange.com_en_all", ""),
    ("3d printing", "3dprinting.stackexchange.com_en_all", ""),
    ("network engineering", "networkengineering.stackexchange.com_en_all", ""),
    ("appropedia", "appropedia_en_all", "maxi"),
    ("solar", "solar.lowtechmagazine.com_mul_all", ""),
    ("vehicle", "mechanics.stackexchange.com_en_all", ""),
    ("bicycles", "bicycles.stackexchange.com_en_all", ""),
    ("woodworking", "woodworking.stackexchange.com_en_all", ""),
    ("cooking", "cooking.stackexchange.com_en_all", ""),
    ("cooking", "foss.cooking_en_all", ""),
    ("cooking", "based.cooking_en_all", ""),
    ("libretexts", "libretexts.org_en_eng", ""),
    ("libretexts", "libretexts.org_en_workforce", ""),
    ("unix", "unix.stackexchange.com_en_all", ""),
    ("super user", "superuser.com_en_all", ""),
]
OPTIONAL = [("borden", "medcoe.army.mil_en_borden", "")]
MIN_FREE_AFTER_GB = 6.0


def find(q, name, fl):
    hit = None
    for d in k.parse(k.search(q, count=100)):
        if d["name"] == name and (d["flavour"] or "") == fl:
            if hit is None or d["date"] > hit["date"]:
                hit = d
    return hit


def free_gb():
    return shutil.disk_usage(DEST).free / 1e9


def fetch(q, name, fl, gate=False):
    if glob.glob(os.path.join(DEST, name + "_*.zim")):
        print("HAVE", name, flush=True)
        return
    hit = find(q, name, fl)
    if not hit:
        print("MISSING", name, flush=True)
        return
    gb = hit["size"] / 1e9
    if gate and free_gb() - gb < MIN_FREE_AFTER_GB:
        print("SKIP (not enough headroom)", name, "%.2f GB, free %.1f GB" % (gb, free_gb()), flush=True)
        return
    print("GET", name, "%.2f GB" % gb, flush=True)
    r = subprocess.run(["aria2c", "-c", "-x4", "-s4", "--console-log-level=warn",
                        "--summary-interval=300", "--check-integrity=true", "-d", DEST, hit["href"]])
    print("DONE" if r.returncode == 0 else "FAIL(%d)" % r.returncode, name, flush=True)


for q, name, fl in WANT:
    try:
        fetch(q, name, fl)
    except Exception as e:
        print("ERROR", name, e, flush=True)
for q, name, fl in OPTIONAL:
    try:
        fetch(q, name, fl, gate=True)
    except Exception as e:
        print("ERROR", name, e, flush=True)
print("FETCH3_FINISHED free=%.1f GB" % free_gb(), flush=True)
