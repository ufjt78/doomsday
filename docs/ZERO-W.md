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

## Open question 1: a Kiwix that runs on ARMv6 (must resolve first)

Debian's 32-bit (`armhf`) packages are built for ARMv7, and an ARMv7 binary stops with "Illegal instruction" on a
Zero. Nothing was confirmed while writing this repo:

* It is **not** established that Debian's current release ships a 32-bit `kiwix-tools` at all.
* The Kiwix project has published pre-built binaries for several CPUs. Whether a current ARMv6 build exists has not
  been checked (the download site blocks automated access).

Options, in order of effort:

1. Check the Kiwix release directory (`download.kiwix.org/release/kiwix-tools/`) by hand for an `armv6` build.
2. Build `kiwix-tools` for ARMv6 in a container on a PC (it needs `libkiwix` and `libzim`; the Kiwix docs describe
   cross-compiling).
3. Run kiwix on a different machine (not standalone, so only a fallback).

Whatever you get, place `kiwix-serve` and `kiwix-manage` in one folder and set `KIWIX_BIN_DIR` in `config/device.env`.
`provision.sh install` runs `kiwix-serve --version` and stops with a clear message if the binary does not run on
this CPU. Downloading and running a binary is a decision for the device owner; the scripts never fetch one
themselves.

## Build steps

1. Imager: Raspberry Pi OS Lite (32-bit). Settings: hostname `doomsday-zero`, enable SSH with a key, enter home Wi-Fi.
   Use a good 128 GB card (A1 or A2 rated).
2. Boot, SSH in, clone this repo, `cp config/device.env.example config/device.env`, set `AP_SSID` (for example
   `Doomsday-2` so it does not collide with another device), `REQUIRE_PIN`, `KIWIX_BIN_DIR`.
   For a device you give away, leave `HOME_WIFI_SSID` empty.
3. `sudo ./provision/provision.sh install --profile pi-zero`
4. Shut down. Move the card to a Linux machine with a card reader and copy the content store across
   (`BUILDING.md`, "the fast route"). Include a prebuilt `index.db` from the 3B+.
5. Put the card back. `sudo ./provision/provision.sh finalize` then `tests/selftest.sh`.
6. Test the hotspot: `sudo doomsday-net ap 10` starts it for 10 minutes and then returns to home Wi-Fi. Join it from
   a phone, check the landing page opens by itself, search, play an audio chapter, load the map.
7. `sudo ./provision/provision.sh lock`, reboot, run the self-test again (including an upload), and pull the power
   a few times.

## What to measure (to decide if the Zero is usable)

* Landing page and a Kiwix article load time over the hotspot.
* A library search ("tourniquet", "resistor") time. Anything over about 20 seconds needs `practical` scope only.
* Audio streaming with two phones at once.
* Free RAM (`free -m`) with the overlay on, after an hour of use.
* Temperature and power draw (a 5 V 1 A supply is plenty).

Record the numbers here. If the Zero is too slow for the full library, the answer is a smaller tier on the Zero,
not a different codebase.
