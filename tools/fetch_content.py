#!/usr/bin/env python3
"""Download and verify the content listed in content/manifest.json.

  fetch_content.py --root /srv --tier lite|full [--manifest core.json --manifest regions/XX/manifest.json] [--dry-run] [--only zim,pdf,audio,...]

* Resumable: partial downloads are kept as <file>.part and continued (aria2c if installed, otherwise curl).
* Idempotent: a file that already exists with the right size (and sha256, when the entry has one) is skipped.
* Entries marked "mutable" (pages that publishers re-issue) only warn on a checksum mismatch.
* Entries without a url are reported, never guessed.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time

UA = "Mozilla/5.0 (Doomsday offline kit builder)"
TIERS = {"lite": {"lite"}, "full": {"lite", "full"}}


def sha256_of(path, bufsize=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(bufsize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


VERIFIED = {}          # dest -> sha256 already checked on this device (persist/verified.json)
VERIFIED_PATH = None


def load_verified(root):
    global VERIFIED, VERIFIED_PATH
    VERIFIED_PATH = os.path.join(root, "persist", "verified.json")
    try:
        VERIFIED = json.load(open(VERIFIED_PATH))
    except (OSError, ValueError):
        VERIFIED = {}


def save_verified():
    if not VERIFIED_PATH:
        return
    try:
        os.makedirs(os.path.dirname(VERIFIED_PATH), exist_ok=True)
        with open(VERIFIED_PATH + ".tmp", "w") as f:
            json.dump(VERIFIED, f)
        os.replace(VERIFIED_PATH + ".tmp", VERIFIED_PATH)
    except OSError:
        pass


def have(entry, dest, check=True):
    """True if dest is present and good. A file of the right size is checksummed once (then remembered), so a
    file damaged by an interrupted or bad download is caught and fetched again."""
    if not os.path.isfile(dest):
        return False
    size = entry.get("bytes")
    if size and os.path.getsize(dest) != size:
        return False
    want = entry.get("sha256")
    if not check or not want or entry.get("mutable"):
        return True
    if VERIFIED.get(entry["dest"]) == want:
        return True
    print("checking %s" % entry["dest"], flush=True)
    if sha256_of(dest) == want:
        VERIFIED[entry["dest"]] = want
        save_verified()
        return True
    print("DAMAGED (checksum mismatch), will download again:", entry["dest"], flush=True)
    os.replace(dest, dest + ".bad")
    return False


def download(url, dest):
    part = dest + ".part"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if shutil.which("aria2c"):
        # --async-dns=false: aria2's own resolver times out on some networks ("Timeout while contacting DNS
        # servers"); the system resolver is reliable. --max-tries/--retry-wait ride out short Wi-Fi drops.
        # Quiet: no progress readout or result table (one log line per file); errors still print.
        # Live progress: run doomsday-progress.
        # Accept: */* and --follow-metalink=false: download.kiwix.org (MirrorBrain) otherwise answers aria2
        # with a Metalink mirror list, which aria2 saved in place of the file.
        # DOOMSDAY_DL_CONN / DOOMSDAY_DL_LIMIT come from the device profile (gentler on a Pi Zero).
        conn = os.environ.get("DOOMSDAY_DL_CONN", "4")
        cmd = ["aria2c", "-c", "-x" + conn, "-s" + conn, "--async-dns=false", "--max-tries=5", "--retry-wait=10",
               "--max-overall-download-limit=" + os.environ.get("DOOMSDAY_DL_LIMIT", "0"),
               "--follow-metalink=false", "--header=Accept: */*",
               "--console-log-level=error", "--summary-interval=0", "--show-console-readout=false", "--file-allocation=none",
               "--download-result=hide",
               "--user-agent=" + UA, "-d", os.path.dirname(part), "-o", os.path.basename(part), url]
    else:
        cmd = ["curl", "-sSfL", "-C", "-", "-A", UA, "--limit-rate", os.environ.get("DOOMSDAY_DL_LIMIT", "0"), "--retry", "5", "--retry-delay", "5", "-o", part, url]
    # A .part that holds an XML/HTML page (an earlier mirror list or error page) would be "resumed" into a
    # corrupt file; throw it away first.
    try:
        with open(part, "rb") as f:
            head = f.read(64).lstrip()
        if head.startswith(b"<"):
            os.remove(part)
    except OSError:
        pass
    for attempt in range(3):
        if attempt:
            print("  retrying in %d s (attempt %d of 3)" % (30 * attempt, attempt + 1), flush=True)
            time.sleep(30 * attempt)
        rc = subprocess.call(cmd)
        if rc == 0 and os.path.exists(part):
            os.replace(part, dest)
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/srv")
    ap.add_argument("--tier", default="full", choices=sorted(TIERS))
    ap.add_argument("--manifest", action="append", help="manifest file; repeat for the core list plus a region list")
    ap.add_argument("--only", default="", help="comma list of kinds (zim,pdf,audio,...)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    load_verified(a.root)

    manifests = a.manifest or [os.path.join(os.path.dirname(__file__), "..", "content", "manifest.json")]
    items = []
    for path in manifests:
        items += json.load(open(path))["items"]
    only = {k for k in a.only.split(",") if k}
    want = [e for e in items if e.get("tier", "full") in TIERS[a.tier] and (not only or e["kind"] in only)]
    total = sum(e.get("bytes", 0) for e in want)
    free = shutil.disk_usage(a.root).free
    print("%d items, %.1f GB for tier '%s'; %.1f GB free under %s" % (len(want), total / 1e9, a.tier, free / 1e9, a.root))
    todo_bytes = sum(e.get("bytes", 0) for e in want if not have(e, os.path.join(a.root, e["dest"]), check=False))
    if todo_bytes > free - 3e9 and not a.dry_run:
        sys.exit("Not enough free space: need %.1f GB more than 3 GB spare." % ((todo_bytes - free + 3e9) / 1e9))

    ok = skipped = failed = nourl = 0
    problems = []
    todo = [e for e in want if not have(e, os.path.join(a.root, e["dest"]), check=False)]
    done_bytes = 0

    def progress(e, i):
        # Read by doomsday-progress for its live status line.
        try:
            os.makedirs("/run/doomsday", exist_ok=True)
            with open("/run/doomsday/progress.json.tmp", "w") as f:
                json.dump({"i": i, "n": len(todo), "file": e["dest"], "part": os.path.join(a.root, e["dest"]) + ".part",
                           "bytes": e.get("bytes", 0), "done_bytes": done_bytes, "todo_bytes": todo_bytes,
                           "failed": failed, "t": time.time()}, f)
            os.replace("/run/doomsday/progress.json.tmp", "/run/doomsday/progress.json")
        except OSError:
            pass

    i = 0
    for e in want:
        dest = os.path.join(a.root, e["dest"])
        if have(e, dest):
            skipped += 1
            continue
        url = e.get("url")
        if not url:
            nourl += 1
            problems.append("no url: " + e["dest"] + (" (" + e["how"] + ")" if e.get("how") else ""))
            continue
        i += 1
        print("[%d/%d] GET %s %.0f MB" % (i, len(todo), e["dest"], e.get("bytes", 0) / 1e6), flush=True)
        if a.dry_run:
            continue
        progress(e, i)
        if not download(url, dest):
            failed += 1
            problems.append("download failed: " + e["dest"])
            continue
        want_sha = e.get("sha256")
        if want_sha:
            got = sha256_of(dest)
            if got == want_sha:
                VERIFIED[e["dest"]] = want_sha
                save_verified()
            if got != want_sha:
                msg = "checksum mismatch: " + e["dest"]
                if e.get("mutable"):
                    print("WARN (publisher may have updated this file):", msg)
                else:
                    os.rename(dest, dest + ".bad")
                    failed += 1
                    problems.append(msg)
                    continue
        ok += 1
        done_bytes += e.get("bytes", 0)
    try:
        os.remove("/run/doomsday/progress.json")
    except OSError:
        pass
    print("\ndownloaded %d, already present %d, failed %d, no-url %d" % (ok, skipped, failed, nourl))
    for p in problems:
        print(" -", p)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
