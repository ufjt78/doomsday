import json
import os
import time
import urllib.request

UA = {"User-Agent": "doomsday-builder/1.0"}


def getjson(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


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
