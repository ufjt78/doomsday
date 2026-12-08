# Architecture

```
phone --Wi-Fi--> Pi (hotspot 10.42.0.1)
                  |
                nginx :80 ----------- static pages and files under /srv/www
                  |  /kiwix/        -> kiwix-serve 127.0.0.1:8080 (ZIM library)
                  |  /search/api    -> doomsday-web 127.0.0.1:8090 (local + library search)
                  |  /docs/api/*    -> doomsday-web (upload, delete, list)
                  |  /docs/files/   -> uploaded documents (served from the persistent store)
                  `  captive-portal probe URLs -> redirect to the landing page
```

## Pieces

| Piece | Where | Job |
|---|---|---|
| nginx | `src/nginx/` | Serves everything on port 80; proxies the two helpers; redirects phone "is there internet?" probes to the landing page so phones open it automatically |
| kiwix-serve | `src/systemd/kiwix.service` | Serves the ZIM files listed in `/srv/kiwix/library.xml` |
| doomsday-web | `src/lib/doomsday/web.py` | Small Python service: document upload/delete/list and the universal search API |
| search index | `src/lib/doomsday/dsearch.py`, `reindex.py` | SQLite FTS5 index over guide entries, audiobook titles, every PDF page, the pages themselves and uploaded documents. Library (ZIM) search is delegated to kiwix-serve |
| Wi-Fi mode | `src/sbin/doomsday-net` | At boot: join home Wi-Fi if it connects within about a minute, otherwise start the open hotspot. `doomsday-net ap|client|status` |
| captive DNS | `src/networkmanager/` | Resolves every name to the Pi while the hotspot is up |
| pages | `src/www/` | Hand-written static HTML; no build step, no JavaScript framework |

## Read-only root and the persistent store

The Pi is meant to be unplugged without warning, so the root filesystem runs as an `overlayroot` (tmpfs) overlay:
all changes live in RAM and vanish at reboot. Two things still need to survive, uploaded documents and the search
index. They live in `/srv/persist` on the real (lower) filesystem, mounted at `/media/root-ro` when the overlay is on.
For a few seconds around each upload, delete or reindex, `doomsday-web` remounts `/media/root-ro` read-write
(through one narrow sudoers rule for the `doomsday` user) and then back to read-only. `doomsday-paths` makes
`/run/doomsday/persist` point at the right place whether or not the overlay is active.

Consequence: a power cut during the few seconds of a write can lose that one upload, but cannot corrupt the rest.
Uploads write to `<name>.part`, fsync and rename. The self-test confirms the filesystem is read-only again afterwards.

To change anything permanent: `sudo raspi-config nonint disable_overlayfs`, reboot, make the change, then
`enable_overlayfs` and reboot.

## Security model

* The hotspot is open on purpose (no password to remember in an emergency). Treat everything on the device as public.
* Anyone on the hotspot can start an update from the Update page. It needs a Wi-Fi network with internet and
  typing UPDATE, runs at most once per 10 minutes, and installs only tagged releases from GitHub over HTTPS with
  checksummed downloads, so the realistic misuse is taking the device offline for a while. The Wi-Fi password
  is passed on stdin to `doomsday-update` (one sudoers rule) and deleted after the update.
* There is no upload PIN: anyone on the Wi-Fi can upload to and delete from `/docs/`. The size and free-space limits below are the only guard.
* Uploaded files are served with `X-Content-Type-Options: nosniff`; HTML, SVG and XML are served with a CSP `sandbox`
  so an uploaded page cannot run scripts against the site.
* Limits: 2 GB per upload, and uploads refuse to leave less than 3 GB free.
* The services run as the unprivileged `doomsday` user. The only privilege it has is the two `mount -o remount` commands.
* SSH is for the builder, not for users. Use key authentication and change the default password.

## Search

`/search/api?q=<text>&scope=local|kiwix&k=practical|all`

* `local`: FTS5 over the index above (AND of all terms first, falling back to OR; prefix match on the last term;
  at most two hits per document; page-number links into PDFs).
* `kiwix`: asks kiwix-serve to search across the single-language books. Multilingual books are left out because
  kiwix-serve refuses a search that mixes languages. `practical` leaves out the huge Wikipedia so survival
  results are not buried.
