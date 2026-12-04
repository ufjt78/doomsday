#!/usr/bin/env python3
"""Pick LibriVox (public domain) audiobooks from archive.org and download 64 kbps MP3s."""
import json, os, re, sys, time, urllib.parse, urllib.request

OUT = "/srv/www/audio"
UA = {"User-Agent": "DoomsdayPi/1.0 (personal offline audiobook shelf)"}
# (search title, author keyword that must appear in creator)
WANT = [
    ("Camping and Woodcraft", "Kephart"),
    ("Walden", "Thoreau"),
    ("Robinson Crusoe", "Defoe"),
    ("The Swiss Family Robinson", "Wyss"),
    ("Treasure Island", "Stevenson"),
    ("The Call of the Wild", "London"),
    ("The Adventures of Sherlock Holmes", "Doyle"),
    ("The Hound of the Baskervilles", "Doyle"),
    ("Pride and Prejudice", "Austen"),
    ("Alice's Adventures in Wonderland", "Carroll"),
    ("The Art of War", "Sun"),
    ("Meditations", "Aurelius"),
    ("Twenty Thousand Leagues Under the Sea", "Verne"),
    ("Around the World in Eighty Days", "Verne"),
    ("The Time Machine", "Wells"),
    ("The Adventures of Tom Sawyer", "Twain"),
    ("Adventures of Huckleberry Finn", "Twain"),
    ("The Wonderful Wizard of Oz", "Baum"),
    ("Grimms' Fairy Tales", "Grimm"),
    ("The Jungle Book", "Kipling"),
    ("Frankenstein", "Shelley"),
    ("Dracula", "Stoker"),
    ("A Tale of Two Cities", "Dickens"),
    ("Anne of Green Gables", "Montgomery"),
    ("Little Women", "Alcott"),
    ("The Count of Monte Cristo", "Dumas"),
]

def get(url, binary=False, tries=4):
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                d = r.read()
                return d if binary else d.decode("utf-8", "replace")
        except Exception as e:
            last = e
            time.sleep(3 * (i + 1))
    raise last

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def pick(title, author):
    q = 'collection:librivoxaudio AND title:("%s")' % title.replace('"', "")
    url = ("https://archive.org/advancedsearch.php?q=" + urllib.parse.quote(q) +
           "&fl[]=identifier&fl[]=title&fl[]=creator&fl[]=downloads&sort[]=downloads+desc&rows=15&output=json")
    docs = json.loads(get(url))["response"]["docs"]
    for d in docs:
        t = norm(d.get("title", ""))
        c = d.get("creator", "")
        c = " ".join(c) if isinstance(c, list) else c
        if norm(title) in t and author.lower() in c.lower() and "dramatic" not in t and "abridged" not in t:
            return d
    return None

os.makedirs(OUT, exist_ok=True)
books = []
for title, author in WANT:
    try:
        d = pick(title, author)
        if not d:
            print("NOMATCH", title, flush=True)
            continue
        ident = d["identifier"]
        meta = json.loads(get("https://archive.org/metadata/" + ident))
        files = [f for f in meta.get("files", []) if f.get("format") == "64Kbps MP3"]
        files.sort(key=lambda f: f["name"])
        if not files:
            print("NOFILES", ident, flush=True)
            continue
        total = sum(int(f.get("size", 0)) for f in files)
        dest = os.path.join(OUT, ident)
        os.makedirs(dest, exist_ok=True)
        print("GET", ident, "|", d.get("title"), "|", len(files), "files", "%.0f MB" % (total / 1e6), flush=True)
        names = []
        for f in files:
            p = os.path.join(dest, f["name"])
            if not (os.path.exists(p) and os.path.getsize(p) == int(f.get("size", -1))):
                data = get("https://archive.org/download/%s/%s" % (ident, urllib.parse.quote(f["name"])), True)
                open(p, "wb").write(data)
            names.append({"file": f["name"], "title": f.get("title") or f["name"], "len": f.get("length", "")})
            time.sleep(0.3)
        cr = d.get("creator", "")
        cr = ", ".join(cr) if isinstance(cr, list) else cr
        books.append({"id": ident, "title": d.get("title"), "author": cr, "mb": round(total / 1e6), "tracks": names})
        json.dump(books, open(OUT + "/books.json", "w"), indent=1)
    except Exception as e:
        print("ERR", title, str(e)[:100], flush=True)
print("AUDIO_DONE", len(books), flush=True)
