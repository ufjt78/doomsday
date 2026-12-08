#!/usr/bin/env python3
"""Doomsday helper: document upload API and universal search, behind nginx on 127.0.0.1:8090."""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsearch as ds  # noqa: E402

MAX_UPLOAD = 2 * 1024 ** 3
UPDATE_DIR = "/var/lib/doomsday/update"
UPDATE_LAST = [0.0]
MIN_FREE = 3 * 1024 ** 3
KIWIX = "http://127.0.0.1:8080/kiwix"
_names = [0.0, []]


def clean_part(s):
    s = re.sub(r'[\x00-\x1f<>:"|?*\\]', "", s).strip().strip(".")
    return s[:120]


def clean_rel(name):
    parts = [clean_part(p) for p in name.split("/") if p.strip()]
    parts = [p for p in parts if p and p not in (".", "..")]
    if not parts or len(parts) > 2:
        return None
    rel = "/".join(parts)
    return None if rel.endswith(".part") else rel


def unique(rel):
    base, ext = os.path.splitext(rel)
    cand, n = rel, 1
    while os.path.exists(os.path.join(ds.DOCS, cand)):
        n += 1
        cand = "%s (%d)%s" % (base, n, ext)
    return cand


def list_docs():
    out = []
    for root, _dirs, files in os.walk(ds.DOCS):
        for f in files:
            if f.endswith(".part"):
                continue
            p = os.path.join(root, f)
            st = os.stat(p)
            out.append({"path": os.path.relpath(p, ds.DOCS), "size": st.st_size, "mtime": int(st.st_mtime)})
    out.sort(key=lambda x: x["path"].lower())
    return out


def bg_index(rel):
    try:
        with ds.WRITABLE:
            c = ds.connect(rw=True)
            c.execute("DELETE FROM docs WHERE src=?", ("doc:" + rel,))
            ds.index_doc_file(c, rel)
            c.commit()
            c.close()
    except Exception as e:
        print("index error:", e, file=sys.stderr, flush=True)


def bg_unindex(rel):
    try:
        with ds.WRITABLE:
            c = ds.connect(rw=True)
            c.execute("DELETE FROM docs WHERE src=?", ("doc:" + rel,))
            c.commit()
            c.close()
    except Exception as e:
        print("unindex error:", e, file=sys.stderr, flush=True)


def book_names():
    if time.time() - _names[0] < 120 and _names[1]:
        return _names[1]
    xml = urllib.request.urlopen(KIWIX + "/catalog/v2/entries?count=500", timeout=20).read().decode("utf-8", "replace")
    names = []
    for ent in xml.split("<entry>")[1:]:
        lm = re.search(r"<language>([^<]*)</language>", ent)
        if lm and "," in lm.group(1):
            continue  # multilingual books make kiwix-serve reject the whole search
        m = re.search(r'type="text/html"\s+href="/kiwix/content/([^"/]+)"', ent)
        if m:
            names.append(m.group(1))
    _names[0], _names[1] = time.time(), names
    return names


def snippet_html(el):
    if el is None:
        return ""
    raw = ET.tostring(el, encoding="unicode")
    raw = re.sub(r"^<description[^>]*>", "", raw.strip())
    raw = re.sub(r"</description>\s*$", "", raw)
    raw = raw.replace("<b>", "\x02").replace("</b>", "\x03")
    raw = re.sub(r"<[^>]+>", "", raw)
    raw = re.sub(r"\s+", " ", html.unescape(raw))[:380]
    out = html.escape(raw).replace("\x02", "<b>").replace("\x03", "</b>")
    if out.count("<b>") > out.count("</b>"):
        out += "</b>"
    return out


def kiwix_search(q, practical):
    params = [("pattern", q), ("format", "xml"), ("pageLength", "15")]
    if practical:
        for n in book_names():
            if not n.startswith("wikipedia_en_top"):
                params.append(("books.name", n))
    raw = urllib.request.urlopen(KIWIX + "/search?" + urllib.parse.urlencode(params), timeout=110).read()
    ch = ET.fromstring(raw).find("channel")
    total = ch.findtext("{http://a9.com/-/spec/opensearch/1.1/}totalResults") or ""
    items = []
    for it in ch.findall("item"):
        s = snippet_html(it.find("description"))
        book = it.find("book/title")
        items.append({"title": it.findtext("title") or "", "url": it.findtext("link") or "", "snippet": s,
                      "section": book.text if book is not None else ""})
    return {"total": total, "items": items}


def update_status():
    def read(p, default=""):
        try:
            return open(p).read()
        except OSError:
            return default
    log = read(UPDATE_DIR + "/log").strip().splitlines()[-12:]
    return {"version": read(ds.WWW + "/version.txt", "unknown").strip(),
            "updating": os.path.exists(UPDATE_DIR + "/pending"), "log": log}


def start_update(body):
    """Hand the request to doomsday-update (root, via one sudoers rule). The password goes over stdin only."""
    ssid = str(body.get("ssid", "")).strip()
    psk = str(body.get("psk", ""))
    if body.get("confirm") != "UPDATE":
        return 400, {"error": "Type UPDATE to confirm."}
    if not 1 <= len(ssid.encode()) <= 32 or any(ord(c) < 32 for c in ssid):
        return 400, {"error": "Enter the Wi-Fi network name."}
    if psk and not 8 <= len(psk) <= 63:
        return 400, {"error": "Wi-Fi passwords are 8 to 63 characters (leave it empty for an open network)."}
    if os.path.exists(UPDATE_DIR + "/pending") or time.time() - UPDATE_LAST[0] < 600:
        return 409, {"error": "An update was already started. Wait for it to finish."}
    UPDATE_LAST[0] = time.time()
    p = subprocess.Popen(["/usr/bin/sudo", "-n", "/usr/local/sbin/doomsday-update", "--web"],
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    p.stdin.write((json.dumps({"ssid": ssid, "psk": psk}) + "\n").encode())
    p.stdin.close()
    return 200, {"ok": True}


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "doomsday"

    def log_message(self, *a):
        pass

    def send_json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        if code >= 300:
            self.send_header("Connection", "close")
            self.close_connection = True
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        if u.path == "/docs/api/list":
            free = shutil.disk_usage(ds.DOCS).free
            self.send_json(200, {"files": list_docs(), "free_gb": round(free / 1e9, 1),
                                 "max_mb": MAX_UPLOAD // 2 ** 20})
        elif u.path == "/update/api/status":
            self.send_json(200, update_status())
        elif u.path == "/search/api":
            q = (qs.get("q", [""])[0] or "")[:200].strip()
            if not q:
                self.send_json(200, {"items": []})
            elif qs.get("scope", ["local"])[0] == "kiwix":
                try:
                    self.send_json(200, kiwix_search(q, qs.get("k", ["practical"])[0] != "all"))
                except Exception as e:
                    self.send_json(200, {"items": [], "error": "Library search failed or timed out (%s)" % type(e).__name__})
            else:
                self.send_json(200, {"items": ds.search_local(q)})
        else:
            self.send_json(404, {"error": "not found"})

    def do_PUT(self):
        u = urllib.parse.urlparse(self.path)
        if u.path != "/docs/api/upload":
            return self.send_json(404, {"error": "not found"})
        rel = clean_rel(urllib.parse.parse_qs(u.query).get("name", [""])[0])
        if not rel:
            return self.send_json(400, {"error": "Bad file name."})
        try:
            length = int(self.headers.get("Content-Length", "-1"))
        except ValueError:
            length = -1
        if length < 0:
            return self.send_json(411, {"error": "Length required."})
        if length > MAX_UPLOAD:
            return self.send_json(413, {"error": "File too large (limit %d MB)." % (MAX_UPLOAD // 2 ** 20)})
        if shutil.disk_usage(ds.DOCS).free - length < MIN_FREE:
            return self.send_json(507, {"error": "Not enough free space on the card."})
        try:
            with ds.WRITABLE:
                rel = unique(rel)
                dest = os.path.join(ds.DOCS, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                tmp = dest + ".part"
                left = length
                with open(tmp, "wb") as f:
                    while left > 0:
                        chunk = self.rfile.read(min(1 << 20, left))
                        if not chunk:
                            break
                        f.write(chunk)
                        left -= len(chunk)
                    f.flush()
                    os.fsync(f.fileno())
                if left:
                    os.remove(tmp)
                    return self.send_json(400, {"error": "Upload was cut off."})
                os.replace(tmp, dest)
        except Exception as e:
            return self.send_json(500, {"error": "Could not save: %s" % e})
        threading.Thread(target=bg_index, args=(rel,), daemon=True).start()
        self.send_json(200, {"ok": True, "path": rel})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/update/api/start":
            try:
                n = min(int(self.headers.get("Content-Length", "0")), 4096)
                body = json.loads(self.rfile.read(n).decode("utf-8"))
            except Exception:
                return self.send_json(400, {"error": "Bad request."})
            code, obj = start_update(body)
            return self.send_json(code, obj)
        if u.path != "/docs/api/delete":
            return self.send_json(404, {"error": "not found"})
        try:
            n = min(int(self.headers.get("Content-Length", "0")), 4096)
            name = json.loads(self.rfile.read(n).decode("utf-8")).get("name", "")
        except Exception:
            return self.send_json(400, {"error": "Bad request."})
        rel = clean_rel(name)
        if not rel or rel != name:
            return self.send_json(400, {"error": "Bad file name."})
        path = os.path.join(ds.DOCS, rel)
        if not os.path.isfile(path):
            return self.send_json(404, {"error": "No such file."})
        try:
            with ds.WRITABLE:
                os.remove(path)
                parent = os.path.dirname(path)
                if os.path.abspath(parent) != os.path.abspath(ds.DOCS) and not os.listdir(parent):
                    os.rmdir(parent)
        except Exception as e:
            return self.send_json(500, {"error": "Could not delete: %s" % e})
        threading.Thread(target=bg_unindex, args=(rel,), daemon=True).start()
        self.send_json(200, {"ok": True})


class S(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 32


if __name__ == "__main__":
    S(("127.0.0.1", 8090), H).serve_forever()
