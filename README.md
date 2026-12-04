# Doomsday

A standalone, offline emergency and knowledge hotspot for a Raspberry Pi. Phones join its open Wi-Fi and browse a
local library: Wikipedia and medical references, a field guide, repair and electronics Q&A, Army field manuals,
maps, audiobooks, recipes, an off-grid solar guide, and your own uploaded documents, with one search box over all of it.
It needs nothing else on the network once built.

Built for Central Florida first (county guides, weather radio, a Florida map). Region material is kept in separate
pages so other places can swap in their own.

## Build a device (about an hour of your time, plus download time)

1. Write **Raspberry Pi OS Lite** to an SD card with Raspberry Pi Imager. Pick the 32-bit image for Pi Zero / Pi 1,
   64-bit for everything else. In Imager's settings turn on SSH and enter your home Wi-Fi so you can reach it.
2. Copy `config/device.env.example` to `config/device.env` and edit it.
3. On the Pi (or over SSH), from a checkout of this repo:

```
sudo ./provision/provision.sh install  --profile pi3     # pi-zero | pi3 | pi4
sudo ./provision/provision.sh content                    # downloads + verifies (resumable)
sudo ./provision/provision.sh finalize                   # library, search index, self-test
sudo ./provision/provision.sh lock                       # read-only root, then reboot
```

Content is big. `TIER=lite` is about 19 GB (fits a 32 GB card); `TIER=full` is about 103 GB (needs 128 GB).
Downloading over Wi-Fi takes many hours; see `docs/BUILDING.md` for the much faster "download once on a PC, copy
with a card reader" route and for building several cards.

## Which Pi?

| Profile | Models | Notes |
|---|---|---|
| `pi-zero` | Zero W, Zero, Pi 1 | 32-bit ARMv6. Slow but works. Needs a Kiwix build for ARMv6, see `docs/ZERO-W.md` |
| `pi3` | 3 B, 3 B+, Zero 2 W | Reference device. Tested. |
| `pi4` | 4, 400, 5 | Same software, more memory. Pi 5 untested. |

## What is in here

```
provision/   the installer
profiles/    per-model settings (memory limits, kiwix source, whether to index on-device)
config/      your device settings (device.env is git-ignored)
src/         code, service files, nginx and hotspot config, page sources
content/     manifest.json (every download, with checksum and url), page data
tools/       manifest generator, content downloader, guide builder, legacy one-off scripts
tests/       selftest.sh (pages, services, search, upload round-trip, read-only check)
docs/        architecture, building, Zero W notes, adding content
```

## Safety and honesty

* The hotspot is **open**. Anything uploaded to `/docs/` is visible to everyone connected. By default uploads
  need a PIN (`REQUIRE_PIN=1`). Do not store IDs or account numbers on it.
* The field guide, pantry recipes and off-grid solar pages are written from general knowledge and public safety
  sources, not by experts. They carry their own warnings. Never eat a plant from a photo alone. Electrical work can
  kill: use a qualified electrician when you can.
* Phone numbers and radio details are for Central Florida and need checking for anywhere else.
* This project does not include, and will not accept contributions of, weapons, explosives or booby-trap manuals.

## Licence

Code: MIT (see `LICENSE`). Content is not in this repo; it is downloaded from its original publishers under their
own licences. See `NOTICE.md`.
