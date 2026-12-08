# Pi Zero W (v1.1) build: first test of the repo

The Zero W is the first target built entirely from this repo. Goal: a blank card to a working device with no card
cloning. Everything below is a test plan; nothing here has been run on a Zero yet.

## What is different from the Pi 3B+

| | Zero W | 3B+ |
|---|---|---|
| CPU | ARMv6, one core, 1 GHz | ARMv8, four cores |
| RAM | 512 MB (shared with the video chip and, in read-only mode, with the overlay) | 1 GB |
| OS | Raspberry Pi OS Lite **32-bit** only | 64-bit |
| Wi-Fi | 2.4 GHz only. Hotspot works but handles few clients; test with 2 to 3 phones | same radio class |
| Speed | Pages are fine. Full-text search over big books is slow. Indexing is far too slow on-device | fine |

Profile `profiles/pi-zero.env` captures this: small memory limits, one nginx worker, and `INDEX_ON_DEVICE=0`
(ship a prebuilt search index).

## Kiwix on ARMv6

Debian's 32-bit (`armhf`) packages are built for ARMv7, and an ARMv7 binary stops with "Illegal instruction" on a
Zero. The `pi-zero` profile therefore installs Kiwix's own ARMv6 release instead
(`kiwix-tools_linux-armv6-3.8.2.tar.gz` from `download.kiwix.org`), pinned by version and checked against a sha256
recorded in `profiles/pi-zero.env`. Nothing to do by hand.

Checked on a PC on 5 Dec 2026 (nothing was run): `kiwix-manage` and `kiwix-search` are marked ARMv6, but
**`kiwix-serve` is marked ARMv7-A**, and one small routine in it uses the ARMv7 `dmb` instruction, which a Zero
cannot run. So the installer proves `kiwix-serve` works before downloading any content: it starts it, fetches a page
and stops it. If that fails, the build stops straight away with a clear message, and the fallbacks are to
cross-compile `kiwix-tools` for ARMv6 or to run Kiwix on another machine. A long-running crash is still possible and
is checked by the self-test at the end, and by using the device for a while.

To use your own build instead, set `KIWIX_BIN_DIR` in `config/device.env`.

## Build steps

1. Imager: Raspberry Pi OS Lite (32-bit). Settings: a hostname such as `doomsday-zero`, enable SSH, enter home Wi-Fi
   (the Zero W is 2.4 GHz only). Use a good 128 GB card (A1 or A2 rated).
2. Boot (the first boot takes 5-10 minutes), SSH in and run, for a device you will give away:

   `curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo REGION=TN AP_SSID=Doomsday-2 FORGET_SETUP_WIFI=1 bash`

   Pick the `REGION` for where it will live (it asks if you leave it out).

   Leave out `FORGET_SETUP_WIFI=1` for one you keep. Expect a day or more: about 100 GB over the Zero's Wi-Fi,
   checksums on a slow CPU, then the search index.
3. Watch with `journalctl -fu doomsday-build`. When it says `BUILD COMPLETE`, reboot.
   The Zero cannot cut its own map (no ARMv6 build of the map tool): copy the state's `.pmtiles` file in from a
   64-bit Pi before the lock step (`REGIONS.md`, "Maps on a Pi Zero"), or use `NO_LOCK=1` and copy it after.
4. Test the hotspot from a phone: the landing page opens by itself, search, play an audio chapter, load the map.

Faster alternative for the content: build the software only (`NO_LOCK=1`), then copy the content store from another
card with a card reader (`BUILDING.md`, "the fast route") and re-run the installer, which skips files already present.

## What to measure (to decide if the Zero is usable)

* Landing page and a Kiwix article load time over the hotspot.
* A library search ("tourniquet", "resistor") time. Anything over about 20 seconds needs `practical` scope only.
* Audio streaming with two phones at once.
* Free RAM (`free -m`) with the overlay on, after an hour of use.
* Temperature and power draw (a 5 V 1 A supply is plenty).

Record the numbers here. If the Zero is too slow for the full library, the answer is a smaller tier on the Zero,
not a different codebase.
