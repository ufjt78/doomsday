# Building a device

> **Status:** the reference Florida device was built by hand on a Pi 3B+, and this installer was written from it.
> The installer has run on real hardware through the download stage, but a full from-scratch build on a Pi 3B+ or
> Pi 4 has not yet been completed end to end. Expect to fix small things the first time.

## Stages

| Command | Does | Needs internet | Time |
|---|---|---|---|
| `provision.sh install --profile X` | packages, user, services, nginx, hotspot profile, pages | yes | 5 to 20 min |
| `provision.sh content` | downloads and verifies the manifest for your `TIER` | yes | hours |
| `provision.sh finalize` | builds the Kiwix library, search index, runs the self-test | no | minutes |
| `provision.sh lock` | enables the read-only root | no | seconds, then reboot |

All stages are re-runnable. `content` skips files that already match their size and checksum.

## The fast route: copy content with a card reader

Downloading 100 GB over a Pi's Wi-Fi takes 6 to 9 hours. Copying from another Linux machine through a USB card
reader takes 1 to 2 hours, and you only download once.

1. Keep one canonical content store (a folder laid out like `/srv`: `kiwix/zim/`, `www/ref/`, `www/audio/`, ...).
   Build or refresh it with `python3 tools/fetch_content.py --root <store> --tier full` on any machine.
2. Image the new card, boot it once so it expands its filesystem, run `provision.sh install`, shut it down.
3. Put the card in a USB reader on a Linux machine (a Pi 3B+ works). Mount the root partition and
   `rsync -a <store>/ /mnt/card/srv/ --exclude persist`.
4. Put the card back, boot, run `provision.sh finalize`, then `lock`.

Windows cannot read the card's ext4 root partition, which is why the copy machine has to be Linux.

## Prebuilt search index (for slow Pis)

`doomsday-reindex` takes about 3 minutes on a Pi 3B+. To skip it on a device, build it once on another Pi and ship
`/srv/persist/index.db`. Put a copy at `content/index.db` (git-ignored) or copy it into the card by hand. `finalize`
installs it when the profile has `INDEX_ON_DEVICE=0`.

## Refreshing the manifest

On a working reference device: `python3 tools/make_manifest.py content/manifest.json`. It reads what is installed,
reads each ZIM's `.meta4` file for the official url and sha256, matches manuals to their exact archive.org file, and
writes a `how` note for anything it cannot give a url for (currently only the map).

Publishers delete old ZIM versions. If a download 404s, find the current release of that book in the Kiwix library,
update the entry, and keep a copy of anything irreplaceable.

## Known gaps

* The field-guide photos and the map's JavaScript, fonts and sprites are fetched from CDNs by `tools/build_guide.sh`
  and `tools/map_assets.sh` and are not checksummed. `maplibre-gl`, `pmtiles` and `basemaps` are fetched by major
  version; pin exact versions before you rely on this long term.
* State maps are built monthly on GitHub (`.github/workflows/maps.yml`) and downloaded by each device, so two
  devices built in different months can have slightly different maps.
* Region packs other than Florida have not been checked by someone local (see `REGIONS.md`).
* No automated link checker yet. Run `tools/fetch_content.py --dry-run` occasionally to see what is missing.
