#!/usr/bin/env python3
"""Doomsday search index (SQLite FTS5) and the writable-window helper for the read-only root."""
import html
import json
import os
import re
import sqlite3
import subprocess
import threading
import urllib.parse
import zipfile

PERSIST = "/run/doomsday/persist"
DB = PERSIST + "/index.db"
DOCS = PERSIST + "/docs"
WWW = "/srv/www"
LOWER = "/media/root-ro"

SCHEMA = ("CREATE VIRTUAL TABLE docs USING fts5("
          "title, body, section UNINDEXED, url UNINDEXED, page UNINDEXED, src UNINDEXED, "
          "tokenize='porter unicode61')")


class Writable:
    """Keep the read-only lower filesystem writable while work is in progress.
    A no-op when the root is plain ext4 (maintenance mode). Re-locks a few seconds after the last user."""

    def __init__(self):
        self.lock = threading.Lock()
        self.count = 0
        self.timer = None

    def _mount(self, mode):
        cmd = ["/usr/bin/mount", "-o", "remount," + mode, LOWER]
        if os.geteuid() != 0:
            cmd = ["/usr/bin/sudo", "-n"] + cmd
        return subprocess.run(cmd, capture_output=True, text=True)

    def __enter__(self):
        with self.lock:
            if self.timer:
                self.timer.cancel()
                self.timer = None
            if self.count == 0 and os.path.ismount(LOWER):
                r = self._mount("rw")
                if r.returncode != 0:
                    raise RuntimeError("could not unlock storage: " + r.stderr.strip())
            self.count += 1
        return self

    def __exit__(self, *exc):
        with self.lock:
            self.count -= 1
            if self.count == 0 and os.path.ismount(LOWER):
                self._arm(4.0, 0)
        return False

    def _arm(self, delay, tries):
        self.timer = threading.Timer(delay, self._relock, [tries])
        self.timer.daemon = True
        self.timer.start()

    def _relock(self, tries):
        with self.lock:
            if self.count > 0:
                return
            os.sync()
            r = self._mount("ro")
            if r.returncode != 0 and tries < 24:
                self._arm(5.0, tries + 1)


WRITABLE = Writable()


def connect(rw=False, path=None):
    path = path or DB
    if rw:
        c = sqlite3.connect(path, timeout=60)
        c.execute("PRAGMA journal_mode=DELETE")
        c.execute("PRAGMA synchronous=FULL")
        if not c.execute("SELECT name FROM sqlite_master WHERE name='docs'").fetchone():
            c.execute(SCHEMA)
        return c
    return sqlite3.connect("file:%s?mode=ro" % path, uri=True, timeout=30)


def clean_ws(t):
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


def strip_html(s):
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    return clean_ws(html.unescape(s))


def pdf_pages(path):
    try:
        out = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", path, "-"],
                             capture_output=True, timeout=900).stdout
    except Exception:
        return []
    return [clean_ws(p) for p in out.decode("utf-8", "replace").split("\f")]


def add_row(c, title, body, section, url, page="", src=""):
    c.execute("INSERT INTO docs(title, body, section, url, page, src) VALUES (?,?,?,?,?,?)",
              (title, body, section, url, str(page), src))


def add_pdf(c, path, url, title, section, src=""):
    n = 0
    for i, pg in enumerate(pdf_pages(path), 1):
        if len(pg) >= 25:
            add_row(c, title, pg, section, url, i, src)
            n += 1
    if n == 0:
        add_row(c, title, "", section, url, "", src)
    return n


TEXT_EXT = {".txt", ".md", ".csv", ".log", ".json", ".xml", ".yml", ".yaml", ".ini", ".conf", ".rtf"}


def index_doc_file(c, rel):
    path = os.path.join(DOCS, rel)
    ext = os.path.splitext(rel)[1].lower()
    title = os.path.splitext(os.path.basename(rel))[0].replace("_", " ")
    url = "/docs/files/" + urllib.parse.quote(rel)
    src = "doc:" + rel
    section = "My documents"
    if ext == ".pdf":
        add_pdf(c, path, url, title, section, src)
        return
    body = ""
    try:
        if ext in TEXT_EXT:
            with open(path, "rb") as fh:
                body = clean_ws(fh.read(4 << 20).decode("utf-8", "replace"))
        elif ext in (".html", ".htm"):
            with open(path, "rb") as fh:
                body = strip_html(fh.read(4 << 20).decode("utf-8", "replace"))
        elif ext == ".docx":
            with zipfile.ZipFile(path) as z:
                body = strip_html(z.read("word/document.xml").decode("utf-8", "replace"))
    except Exception:
        body = ""
    add_row(c, title, body[:2_000_000], section, url, "", src)


def _www(p):
    return os.path.join(WWW, p)


def reindex_all(log=print):
    tmp = DB + ".new"
    with WRITABLE:
        if os.path.exists(tmp):
            os.remove(tmp)
        c = sqlite3.connect(tmp)
        c.execute("PRAGMA journal_mode=DELETE")
        c.execute(SCHEMA)
        # field guide
        n = 0
        for e in json.load(open(_www("guide/data.json"))):
            body = " ".join(x for x in [e.get("sci", ""), e.get("cat", ""), e.get("flag", ""), e.get("note", "")] if x)
            add_row(c, e["name"], body, "Field guide", "/guide/#" + e["id"], "", "guide")
            n += 1
        log("guide entries: %d" % n)
        # audiobooks
        n = 0
        for b in json.load(open(_www("audio/books.json"))):
            tracks = " ".join(t.get("title", "") for t in b.get("tracks", []))
            add_row(c, b["title"], (b.get("author", "") + " " + tracks), "Audiobooks", "/audio/#" + b["id"], "", "audio")
            n += 1
        log("audiobooks: %d" % n)
        # garden and local PDFs
        try:
            labels_r = json.load(open(_www("region.json"))).get("search_labels", {})
        except (OSError, ValueError):
            labels_r = {}
        for d, label in (("garden", labels_r.get("garden", "Gardening")), ("local", labels_r.get("local", "Local help"))):
            if not os.path.exists(_www(d + "/index.html")):
                continue
            page = open(_www(d + "/index.html")).read()
            for href, t, _desc in re.findall(r'<a class="doc[^"]*" href="(pdf/[^"]+\.pdf)"><b>(.*?)</b><span>(.*?)</span>', page):
                p = _www(d + "/" + href)
                if os.path.exists(p):
                    k = add_pdf(c, p, "/%s/%s" % (d, href), html.unescape(t), label, d)
                    log("  %s: %s (%d pages)" % (d, html.unescape(t)[:50], k))
        # reference PDFs
        labels = {"army": "Army manuals", "electronics": "Electronics", "power": "Power and solar", "food": "Food and canning"}
        if os.path.exists(_www("ref/manifest.json")):
            for m in json.load(open(_www("ref/manifest.json"))):
                p = _www("ref/" + m["file"])
                if os.path.exists(p):
                    k = add_pdf(c, p, "/ref/" + m["file"], m["title"], labels.get(m["cat"], m["cat"]), "ref")
                    log("  ref: %s (%d pages)" % (m["title"][:50], k))
        # plain pages
        for p, label in (("index.html", "Phone numbers and quick cards"), ("radio/index.html", "Weather radio"),
                         ("local/index.html", "Local help"),
                         ("solar/index.html", "Off-grid solar"), ("food/index.html", "Pantry recipes")):
            if os.path.exists(_www(p)):
                url = "/" + p.replace("index.html", "")
                add_row(c, label, strip_html(open(_www(p)).read()), label, url, "", "pages")
        # uploaded documents
        n = 0
        for root, _dirs, files in os.walk(DOCS):
            for f in files:
                if f.endswith(".part"):
                    continue
                index_doc_file(c, os.path.relpath(os.path.join(root, f), DOCS))
                n += 1
        log("uploaded docs: %d" % n)
        c.commit()
        c.execute("INSERT INTO docs(docs) VALUES('optimize')")
        c.commit()
        rows = c.execute("SELECT count(*) FROM docs").fetchone()[0]
        c.close()
        os.replace(tmp, DB)
        log("index rows: %d" % rows)


def fts_query(q, mode="and"):
    toks = [t.strip("'") for t in re.findall(r"[\w']+", q.lower(), re.U)]
    toks = [t for t in toks if t][:8]
    if not toks:
        return None
    parts = ['"%s"' % t for t in toks]
    parts[-1] += "*"
    return (" AND " if mode == "and" else " OR ").join(parts)


def search_local(q, limit=25):
    try:
        c = connect()
    except sqlite3.Error:
        return []
    rows = []
    for mode in ("and", "or"):
        m = fts_query(q, mode)
        if not m:
            c.close()
            return []
        try:
            rows = c.execute(
                "SELECT title, section, url, page, snippet(docs, 1, char(2), char(3), ' ... ', 28), "
                "bm25(docs, 10.0, 1.0, 0, 0, 0, 0) AS r FROM docs WHERE docs MATCH ? ORDER BY r LIMIT 150", (m,)).fetchall()
        except sqlite3.Error:
            rows = []
        if len(rows) >= 6:
            break
    c.close()
    out, per = [], {}
    for title, section, url, page, snip, _r in rows:
        if per.get(url, 0) >= 2:
            continue
        per[url] = per.get(url, 0) + 1
        link = url + ("#page=%s" % page if page else "")
        s = html.escape(snip or "").replace("\x02", "<b>").replace("\x03", "</b>")
        out.append({"title": title, "section": section + (" - p. %s" % page if page else ""), "url": link, "snippet": s})
        if len(out) >= limit:
            break
    return out
