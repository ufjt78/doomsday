#!/usr/bin/env python3
"""Build the region-specific pages from regions/<CODE>/.

  render_region.py --repo <repo> --region TN --www /srv/www

Writes: index.html, map/index.html, guide/index.html (filled-in templates from src/www),
local/index.html, radio/index.html, garden/index.html (generated), region.json and version.txt.
Plain Python, no dependencies, so it runs the same on every Pi.
"""
import argparse
import html
import json
import os
import re

CSS = """:root{color-scheme:dark light;--bg:#101418;--fg:#e8edf2;--card:#1b222a;--acc:#ffb020;--mut:#9aa7b4;--bad:#ff6b5e}
@media(prefers-color-scheme:light){:root{--bg:#f4f6f8;--fg:#14202b;--card:#fff;--mut:#58677a;--bad:#c62828}}
*{box-sizing:border-box}body{margin:0;font:17px/1.45 system-ui,sans-serif;background:var(--bg);color:var(--fg);padding:14px;max-width:720px;margin:auto}
a{color:var(--acc)}h1{margin:.2em 0}h2{font-size:1.05em;color:var(--acc);margin:18px 0 6px}
a.doc{display:block;background:var(--card);color:var(--fg);text-decoration:none;border-radius:12px;padding:12px 14px;margin:8px 0}
a.doc b{display:block}a.doc span{color:var(--mut);font-size:.88em}
.star{border:2px solid var(--acc)}
.card{background:var(--card);border-radius:12px;padding:12px 14px;margin:8px 0}
.row{display:flex;justify-content:space-between;gap:8px;padding:6px 0;border-top:1px solid #8883}
.row:first-child{border-top:0}.mut{color:var(--mut);font-size:.85em}.big{font-size:1.5em;font-weight:700}
.warn{border:1px solid var(--bad);border-radius:12px;padding:10px 12px;margin:10px 0}
input{width:100%;font:inherit;padding:12px;border-radius:10px;border:1px solid #8886;background:var(--card);color:var(--fg)}
table{width:100%;border-collapse:collapse;font-size:.92em}td,th{text-align:left;padding:6px 4px;border-top:1px solid #8883;vertical-align:top}
.out{color:var(--bad)}"""

COMMON_CARDS = [
    {"title": "Generator safety", "items": [
        "Outdoors only, well away from doors, windows and vents. Carbon monoxide kills.",
        "Never backfeed into a house outlet.",
        "Let it cool before refueling."]},
    {"title": "Water", "items": [
        "Plan about 1 gallon per person per day.",
        "Boil water at a full rolling boil for 1 minute. Let it cool.",
        "No fuel? Plain unscented household bleach: 8 drops per gallon of clear water, wait 30 minutes "
        "(check the label says 5-9% sodium hypochlorite)."]},
    {"title": "Snakebite", "items": [
        "Call 911. Keep still, keep the limb at heart level, remove rings.",
        "No cutting, sucking, ice, or tourniquet."]},
    {"title": "Chainsaw and cleanup", "items": [
        "Gloves, eye protection, boots. Watch for tension in fallen trees.",
        "Ladders and roofs are a top cause of injury after storms."]},
]

e = html.escape


def page(title, body):
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<title>%s - Doomsday</title>\n<style>\n%s\n</style></head><body>\n"
            "<a href=\"/\">&larr; Home</a>\n%s\n</body></html>\n") % (e(title), CSS, body)


def rows(pairs):
    return "\n".join('<div class="row"><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in pairs)


def doc_link(d):
    href, title, desc = d[0], d[1], d[2]
    star = len(d) > 3 and d[3]
    # Keep this exact shape: the search indexer finds PDFs on these pages with a regex.
    return '<a class="doc%s" href="%s"><b>%s</b><span>%s</span></a>' % (" star" if star else "", e(href), e(title), e(desc))


def items_list(items):
    # Items are trusted text from the repo and may contain <b> tags.
    return "<ul>\n" + "\n".join("<li>%s</li>" % i for i in items) + "\n</ul>"


def read_nwr(path):
    tx, counties = {}, []
    for line in open(path, encoding="utf-8"):
        p = line.rstrip("\n").split("|")
        if p[0] == "T":
            tx[p[1]] = {"site": p[2], "freq": p[3], "ok": p[4] == "ok"}
        elif p[0] == "C":
            sts = []
            for s in p[3].split(","):
                m = re.match(r"([A-Z0-9]+)(?:\((.*)\))?$", s)
                sts.append((m.group(1), m.group(2) or ""))
            # Working transmitters first; NWS lists them alphabetically, not by strength.
            counties.append({"name": p[1], "same": p[2], "stations": sts})
    for c in counties:
        c["stations"].sort(key=lambda s: not tx[s[0]]["ok"])
    return tx, counties


def station_text(tx, call, note=""):
    t = tx[call]
    s = "%s %s (%s)" % (t["freq"], t["site"], call)
    if note:
        s += ", " + note + " part"
    if not t["ok"]:
        s += " - OUT OF SERVICE when copied"
    return s


def render_radio(R, nwr_path):
    tx, counties = read_nwr(nwr_path)
    radio = R.get("radio", {})
    out = ['<h1>Weather radio</h1>',
           '<p class="mut">NOAA Weather Radio broadcasts National Weather Service warnings around the clock. '
           'Many hand-crank radios have a weather band.</p>']
    feat = [c for c in counties if c["name"] in radio.get("featured", [])]
    prefer = radio.get("prefer", [])
    for c in feat:
        c["stations"].sort(key=lambda s: (s[0] not in prefer, not tx[s[0]]["ok"]))
    if feat:
        out.append("<h2>%s</h2>" % e(radio.get("featured_title") or "Your area"))
        for c in feat:
            out.append('<div class="card">')
            for i, (call, note) in enumerate(c["stations"]):
                t = tx[call]
                label = "%s transmitter (%s)%s" % (t["site"], call, "" if i == 0 else ", backup")
                cls = "big" if i == 0 else ""
                val = t["freq"] + " MHz" + ("" if t["ok"] else " (out of service)")
                out.append('<div class="row"><span>%s</span><span class="%s">%s</span></div>' % (e(label), cls, e(val)))
            out.append('<div class="row"><span>%s County SAME code</span><b>%s</b></div></div>' % (e(c["name"]), e(c["same"])))
        out.append('<p class="mut">Start with the first frequency. If it is faint, try the others. Range is roughly 40 miles from the transmitter.</p>')
    out.append("<h2>Find your county</h2>")
    out.append('<input id="q" type="search" placeholder="Type your county name" autocomplete="off">')
    out.append('<table id="t"><tr><th>County</th><th>SAME code</th><th>Transmitters that cover it</th></tr>')
    for c in counties:
        st = "<br>".join(e(station_text(tx, call, note)) for call, note in c["stations"])
        out.append('<tr data-n="%s"><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(c["name"].lower()), e(c["name"]), e(c["same"]), st))
    out.append("</table>")
    out.append("<script>document.getElementById('q').oninput=function(){var q=this.value.toLowerCase().trim();"
               "[].forEach.call(document.querySelectorAll('#t tr[data-n]'),function(r){r.style.display=(!q||r.getAttribute('data-n').indexOf(q)>=0)?'':'none'})}</script>")
    if radio.get("neighbors_note"):
        out.append('<p class="mut">%s</p>' % e(radio["neighbors_note"]))
    out.append("<h2>The seven frequencies</h2>")
    out.append('<div class="card">162.400, 162.425, 162.450, 162.475, 162.500, 162.525, 162.550 MHz.'
               '<p class="mut">Channel numbers differ between radios. Set or scan by frequency, or press SCAN and pick the strongest.</p></div>')
    out.append("<h2>Alert radios and the county code</h2>")
    out.append('<div class="card">' + items_list([
        "A SAME radio can wake you only for your county. Enter your county's 6-digit SAME code from the table above.",
        "Many alerts cover nearby counties, so adding a neighbor is reasonable.",
        "Alerts are tested regularly, usually on a weekday late morning. A test is not a real warning.",
        "Alert radios use almost no power when idle. Keep fresh batteries."]) + "</div>")
    out.append("<h2>If the signal is bad</h2>")
    out.append('<div class="card">' + items_list([
        "Extend the antenna fully and move to a window or higher floor.",
        "Keep radios away from computers, chargers and fluorescent lights.",
        "Try AM and FM local news stations as a backup. During storms, local radio often runs continuous coverage."]) + "</div>")
    out.append('<p class="mut">%s Confirm with your radio\'s manual or weather.gov/nwr when you have internet.</p>' % e(radio.get("source", "")))
    return page("Weather radio", "\n".join(out))


def render_local(R):
    L = R["local"]
    out = ["<h1>%s</h1>" % e(L["title"]), '<p class="mut">%s</p>' % e(L.get("intro", ""))]
    if "UNVERIFIED" in R.get("status", ""):
        out.append('<div class="warn">%s</div>' % e(R["status"]))
    if L.get("docs"):
        out.append("<h2>Guides (PDF)</h2>")
        out += [doc_link(d) for d in L["docs"]]
    if L.get("phones"):
        out.append("<h2>Phone numbers</h2>")
        out.append('<div class="card">\n%s\n</div>' % rows(L["phones"]))
    if L.get("after_phones"):
        out.append('<p class="mut">%s</p>' % e(L["after_phones"]))
    for sec in L.get("sections", []):
        out.append("<h2>%s</h2>" % e(sec["title"]))
        out.append('<div class="card">\n%s\n</div>' % items_list(sec["items"]))
    for f in L.get("footer", []):
        out.append('<p class="mut">%s</p>' % e(f))
    return page(L["title"], "\n".join(out))


def render_garden(R):
    G = R["garden"]
    out = ["<h1>%s</h1>" % e(G["title"]), '<p class="mut">%s</p>' % e(G.get("intro", ""))]
    for sec in G.get("sections", []):
        out.append("<h2>%s</h2>" % e(sec["title"]))
        out += [doc_link(d) for d in sec["docs"]]
    out.append("<h2>More</h2>")
    out.append('<a class="doc" href="/kiwix/">Library: Gardening &amp; Landscaping Q&amp;A, Self-Reliance videos<span></span></a>')
    out.append('<a class="doc" href="/guide/">Field guide: plants, hazards and a quick crop planting list<span></span></a>')
    out.append('<p class="mut">%s</p>' % e(G.get("footer", "")))
    return page(G["title"], "\n".join(out))


def fill(template, values):
    s = open(template, encoding="utf-8").read()
    for k, v in values.items():
        s = s.replace("{{%s}}" % k, v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", s)
    if left:
        raise SystemExit("unfilled placeholders in %s: %s" % (template, left))
    return s


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--region", required=True)
    ap.add_argument("--www", required=True)
    a = ap.parse_args()
    rdir = os.path.join(a.repo, "regions", a.region)
    R = json.load(open(os.path.join(rdir, "region.json"), encoding="utf-8"))
    version = open(os.path.join(a.repo, "VERSION")).read().strip()
    src = os.path.join(a.repo, "src", "www")
    H = R["home"]
    btn = lambda href, lab: '<a class="btn" href="%s">%s<small>%s</small></a>' % (href, e(lab[0]), e(lab[1]))
    cards = R.get("cards", []) + COMMON_CARDS
    cards_html = "\n".join("<details><summary>%s</summary>\n%s</details>" % (e(c["title"]), items_list([e(i) for i in c["items"]])) for c in cards)
    common_phones = [["Emergency", "911"], ["Poison Control", "1-800-222-1222"], ["Community help (United Way)", "211"]]
    footer = "Doomsday %s &middot; %s pack" % (e(version), e(R["name"]))
    if "UNVERIFIED" in R.get("status", ""):
        footer += " &middot; region details not yet checked locally"
    write(os.path.join(a.www, "index.html"), fill(os.path.join(src, "index.html"), {
        "BTN_MAP": btn("/map/", H["map"]), "BTN_GARDEN": btn("/garden/", H["garden"]), "BTN_LOCAL": btn("/local/", H["local"]),
        "PHONES": rows(common_phones + R.get("phones", [])), "CARDS": cards_html, "FOOTER": footer}))
    M = R["map"]
    write(os.path.join(a.www, "map", "index.html"), fill(os.path.join(src, "map", "index.html"), {
        "MAP_LABEL": e(M["label"]), "MAP_FILE": M["file"], "MAP_CENTER": json.dumps(M["center"]),
        "MAP_ZOOM": str(M["zoom"]), "MAP_MINZOOM": str(M["minzoom"]), "MAP_BOUNDS": json.dumps(M["bounds"])}))
    write(os.path.join(a.www, "guide", "index.html"), fill(os.path.join(src, "guide", "index.html"), {
        "GUIDE_TITLE": e(R["guide"]["title"]), "CROP_NOTE": e(R["guide"]["crop_note"])}))
    write(os.path.join(a.www, "local", "index.html"), render_local(R))
    write(os.path.join(a.www, "garden", "index.html"), render_garden(R))
    write(os.path.join(a.www, "radio", "index.html"), render_radio(R, os.path.join(rdir, "nwr.txt")))
    write(os.path.join(a.www, "region.json"), json.dumps({"code": R["code"], "name": R["name"], "version": version,
                                                          "search_labels": R.get("search_labels", {})}, indent=1))
    write(os.path.join(a.www, "version.txt"), version + "\n")
    print("rendered %s pages (Doomsday %s) into %s" % (R["name"], version, a.www))


if __name__ == "__main__":
    main()
