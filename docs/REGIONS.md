# Region packs (states)

Everything that depends on where the device lives is in `regions/<CODE>/`. Everything else (Wikipedia,
medicine, manuals, electronics, solar, recipes, audiobooks, search, uploads) is shared.

| Region | Status |
|---|---|
| `FL` Florida | Built for Longwood / Seminole County. Phone numbers checked by the builder. |
| `TN` Tennessee | Statewide. **Unverified**: built from public sources in December 2026, not yet checked by someone who lives there. |

The installer asks which pack to use, or takes `REGION=TN`. One device carries one pack.

## What is in a pack

| File | Becomes | Notes |
|---|---|---|
| `region.json` | Home page buttons, phone numbers and quick cards; `/local/`, `/garden/` pages; map settings; guide title | See below. |
| `nwr.txt` | `/radio/`: every county's SAME code and the NOAA Weather Radio transmitters that cover it | Copied from the NWS county coverage listing. One `T|call|site|MHz|ok/out` line per transmitter, one `C|county|SAME|calls` line per county. |
| `guide.py` | `/guide/`: dangerous animals, toxic and edible plants, invasives, crop planting windows | Same format as `regions/FL/guide.py`. Photos are fetched from Wikimedia Commons at build time. |
| `manifest.json` | The PDFs behind `/local/` and `/garden/` | Same format as `content/manifest.json` (url, bytes, sha256). |

The map is cut from the newest Protomaps world build using `region.json` → `map.bbox` by
`tools/make_map.sh`. That needs a 64-bit Pi or PC; see "Maps on a Pi Zero" below.

### region.json

* `phones`: extra rows for the home page card (911, Poison Control and 211 are always there).
* `cards`: quick cards shown before the shared ones (generator, water, snakebite, chainsaw).
* `local` / `garden`: titles, intro text, PDF lists (`[href, title, description, star?]`), sections, footers.
* `radio.featured` / `radio.prefer`: optional counties to highlight at the top of the radio page, and which
  transmitter to list first for them.
* `status`: put `UNVERIFIED` in it until someone local has checked the pack. The pages then say so.
* `timezone`: used for new devices unless `TIMEZONE` is given.

## Adding a state

1. Copy `regions/TN` to `regions/XX` and edit `region.json`.
2. Weather radio: on any Linux machine with internet, get the NWS listing for the state and write `nwr.txt`.
   The data comes from `https://www.weather.gov/source/nwr/JS/CCL.js` (the page
   `weather.gov/nwr/county_coverage?State=XX` loads it). Keep only that state's rows.
3. Write `guide.py`: the state wildlife agency's venomous snake list, the extension service's toxic plant
   pages, and planting windows for the main growing region.
4. Find the state extension service's home vegetable garden guides and the state or county emergency guides
   that are free PDFs. Download each, check it opens, and add url, size and sha256 to `manifest.json`.
5. Test the pages without a Pi: `python3 tools/render_region.py --repo . --region XX --www /tmp/www`
   (copy `src/www` to `/tmp/www` first) and open the files in a browser.
6. Leave `UNVERIFIED` in `status` until someone who lives there has checked the phone numbers.

## Maps on a Pi Zero

The map tool (go-pmtiles) has no build for the Zero's ARMv6 CPU, so a Zero cannot cut its own map. The easy way:
if another Doomsday with the same state is on your network, build with `MAP_FROM=http://<its address>` and the
installer copies the map from it. Otherwise make the file on any 64-bit Pi or Linux PC and copy it across:

```
sudo bash tools/make_map.sh /tmp/mapout . TN        # writes /tmp/mapout/www/map/tennessee.pmtiles
scp /tmp/mapout/www/map/tennessee.pmtiles pi@doomsday-zero.local:/tmp/
# on the Zero, while it is still writable (before the lock step):
sudo install -m 644 /tmp/tennessee.pmtiles /srv/www/map/
```

Until the file is there, the map page says it is missing; everything else works.
