# Doomsday

A standalone, offline emergency and knowledge hotspot for a Raspberry Pi. Phones join its open Wi-Fi and browse a
local library: Wikipedia and medical references, a field guide, repair and electronics Q&A, Army field manuals,
maps, audiobooks, recipes, an off-grid solar guide, and your own uploaded documents, with one search box over all of it.
It needs nothing else on the network once built.

Each device carries one **state pack**: local phone numbers, emergency guides, every county's weather-radio
details, gardening guides, a field guide of local hazards and plants, and a state map. Packs so far:

| Pack | Status |
|---|---|
| `FL` Florida | Built for Longwood / Seminole County; phone numbers checked |
| `TN` Tennessee | Statewide; **unverified**, not yet checked by someone who lives there |

Adding a state is a folder of data, not new code: see `docs/REGIONS.md`.

## Build a device

1. Write **Raspberry Pi OS Lite** to a 128 GB SD card with Raspberry Pi Imager (32-bit for Pi Zero / Pi 1, 64-bit
   for everything else). In Imager's settings pick a hostname, turn on SSH and enter your home Wi-Fi.
2. Boot the Pi, SSH in, and run:

```
curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo bash
```

That is the whole build. It detects the Pi model, installs everything, downloads and checks the content, builds the
search index, runs a self-test and turns on the read-only root. It runs in the background, so you can close SSH;
watch it with `doomsday-progress` (one live line) or `journalctl -fu doomsday-build` (full log) and reboot when it says `BUILD COMPLETE`. If it is interrupted, run the
same command again and it carries on.

It asks which state pack to install. Options go in front of `bash`, for example a Tennessee device you will give away:

```
curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo REGION=TN AP_SSID=Doomsday-2 FORGET_SETUP_WIFI=1 bash
```

See the top of `install.sh` for the full list. Advanced users can run the stages separately with
`provision/provision.sh` (install, content, finalize, lock).

Content is big. `TIER=lite` is about 19 GB (fits a 32 GB card); `TIER=full` is about 103 GB (needs 128 GB).
Downloading over Wi-Fi takes many hours; see `docs/BUILDING.md` for the much faster "download once on a PC, copy
with a card reader" route and for building several cards.

## Updating

Devices install tagged releases. To update one later, connect it to the internet once and run
`sudo doomsday-update --wifi "Your WiFi"`; it does the rest and re-locks itself. See `docs/UPDATING.md`.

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
regions/     state packs: phone numbers, local guides, weather radio, field guide, map area (docs/REGIONS.md)
content/     manifest.json (every download, with checksum and url), page data
tools/       manifest generator, content downloader, guide builder, legacy one-off scripts
tests/       selftest.sh (pages, services, search, upload round-trip, read-only check)
docs/        architecture, building, Zero W notes, regions, updating
```

## Safety and honesty

* The hotspot is **open**, and so is `/docs/`: anyone connected can view, upload and delete documents.
  Do not store IDs or account numbers on it.
* The field guide, pantry recipes and off-grid solar pages are written from general knowledge and public safety
  sources, not by experts. They carry their own warnings. Never eat a plant from a photo alone. Electrical work can
  kill: use a qualified electrician when you can.
* Phone numbers and guides come from each state pack. A pack marked unverified says so on its pages.
* This project does not include, and will not accept contributions of, weapons, explosives or booby-trap manuals.

## Licence

Code: MIT (see `LICENSE`). Content is not in this repo; it is downloaded from its original publishers under their
own licences. See `NOTICE.md`.
