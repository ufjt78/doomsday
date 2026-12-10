# Updating a device

## For the person who has the device

**From a phone:** join the Doomsday Wi-Fi, open the home page, tap **Update**, enter the name and password of a
Wi-Fi network that has internet (home Wi-Fi or a phone hotspot), type UPDATE and tap Update now. The Doomsday
Wi-Fi goes away while it works and comes back when it is done. Reopen the Update page afterwards to see the
version and the log.

**Over SSH** (or with a keyboard and screen):

```
sudo doomsday-update --wifi "Your WiFi name"
```

It asks for the Wi-Fi password, then does everything by itself: unlocks the card, reboots, downloads the
newest release and any new content, rebuilds the pages and the search index, locks the card again and reboots.
The Doomsday hotspot comes back when it has finished. Uploaded documents are kept.

* `sudo doomsday-update --check` shows the installed and newest versions.
* Leave out `--wifi` if the Pi already knows a network.
* Progress: `doomsday-progress` (one live line), `journalctl -fu doomsday-update`, or the log in `/var/lib/doomsday/update/log`.
* If there is no internet, nothing changes: it re-locks and reboots.

The installed version is shown at the bottom of the home page.

## For whoever maintains the project

Devices only install **tagged releases**, never whatever is on `main`. To ship something:

1. Make the change on `main` and test it on a real Pi.
2. Bump `VERSION` (for example `2.0.0` to `2.1.0`) and commit.
3. Tag it: `git tag v2.1.0 && git push origin v2.1.0`.

New devices and `doomsday-update` both pick the newest `v*` tag.

What an update does: `git checkout` of the new tag in `/opt/doomsday`, then `provision.sh all`. Every stage
is re-runnable: packages and services are reinstalled, pages re-rendered, only missing or changed content is
downloaded (by size and checksum), the guide reuses photos it already has, and the map is kept unless deleted.

### Removing content

`fetch_content.py` only adds. When a ZIM is replaced by a newer version, the old file stays until removed by
hand. (A `removed` list in the manifest is a planned improvement.)

## Devices built before updates existed

The Longwood 3B+ was built by hand, before this repo, so it has no `/opt/doomsday` checkout and
`doomsday-update` refuses to run on it. To move it over once: unlock it, clone the repo to `/opt/doomsday`,
write `config/device.env` with `REGION=FL`, run `provision.sh install` then `finalize`, and lock it again. Its
content is already in place, so nothing large is downloaded.
