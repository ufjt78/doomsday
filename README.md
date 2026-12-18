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

You need a **Raspberry Pi 3 B / 3 B+ or Pi 4**, a 128 GB microSD card and a good power supply. (A Pi Zero W was
tried and is too slow and unstable for the build; it is not supported.)

1. Write **Raspberry Pi OS Lite (64-bit)** to the card with Raspberry Pi Imager. In Imager's settings pick a
   hostname, turn on SSH and enter your home Wi-Fi.
2. Boot the Pi, SSH in, and run:

```
curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo bash
```

That is the whole build. It detects the Pi model, installs everything, downloads and checks the content, builds the
search index, runs a self-test and turns on the read-only root. It runs in the background, so you can close SSH;
watch it with `doomsday-progress` (one live line) or `journalctl -fu doomsday-build` (full log) and reboot when it says `BUILD COMPLETE`. If it is interrupted, run the
same command again and it carries on.

It asks which state pack to install (`FL` or `TN`). Options go in front of `bash`, for example a Florida device:

```
curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo REGION=FL bash
```

or a Tennessee device you will give away (it forgets your home Wi-Fi when the build finishes):

```
curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo REGION=TN AP_SSID=Doomsday-2 FORGET_SETUP_WIFI=1 bash
```

See the top of `install.sh` for the full list. Advanced users can run the stages separately with
`provision/provision.sh` (install, content, finalize, lock).

> **Status:** the from-scratch build has run on real hardware through the download stage but has not yet been
> completed end to end on a Pi 3B+ or Pi 4. If it stops, run the same command again, and please open an issue with
> the last lines of `journalctl -u doomsday-build`.

Content is big. `TIER=lite` is about 19 GB (fits a 32 GB card); `TIER=full` is about 103 GB (needs 128 GB).
Downloading over Wi-Fi takes many hours; see `docs/BUILDING.md` for the much faster "download once on a PC, copy
with a card reader" route and for building several cards.

## Updating

Devices install tagged releases. To update one later, connect it to the internet once and run
`sudo doomsday-update --wifi "Your WiFi"`; it does the rest and re-locks itself. See `docs/UPDATING.md`.

## Ready-made Florida card

The reference device is a Pi 3B+ with the Florida pack. If you would rather copy its 128 GB card than build from
scratch, reach out to me ([@ufjt78](https://github.com/ufjt78), or open an issue) and I can share a card image.
Write it to a 128 GB card with Raspberry Pi Imager ("Use custom") and boot it in a Pi 3B/3B+ or Pi 4. When it
can't find a known Wi-Fi network it starts the open **Doomsday** hotspot about a minute after power-on.
The card image was set up by hand before the installer existed, so `doomsday-update` is not on it; a device you
want to keep updated is best built with the command above.

## Which Pi?

| Profile | Models | Notes |
|---|---|---|
| `pi3` | 3 B, 3 B+ | Reference device. |
| `pi4` | 4, 400 | Same software, more memory. |

Other boards (Pi Zero, Zero 2 W, Pi 1, Pi 2, Pi 5) are refused by the installer.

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
docs/        architecture, building, regions, updating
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
