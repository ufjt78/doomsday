#!/bin/bash
# Get the offline map for a region.
#   make_map.sh <content root> <repo> <REGION>
#
# 1. Download the ready-made file from the "maps" release on GitHub (works on every Pi, including the Zero).
# 2. Or copy it from another Doomsday (MAP_FROM=http://...).
# 3. Or cut it here from the newest Protomaps world build (64-bit only). That step uses the official go-pmtiles tool (pinned version, checksum-verified) and reads only the parts of the
# world file it needs, so it downloads roughly the size of the result (a few hundred MB per state).
# go-pmtiles has no build for ARMv6 (Pi Zero / Pi 1), so a Zero relies on step 1.
set -euo pipefail
ROOT="${1:-/srv}"; REPO="${2:?repo}"; REGION="${3:?region}"
PMTILES_VERSION=1.31.2
declare -A SHA=(
  [aarch64]=f8bd47e7ea866863489cad588fbaf2f31f42e5821f7a03f009b3769f05801cb1
  [x86_64]=3ed7dbf4ec2e6dfe5e25b6f70d1ffc932729f93c86db353bf514dd71010a312f
)
declare -A ASSET=([aarch64]=Linux_arm64 [x86_64]=Linux_x86_64)

read -r FILE BBOX MAXZOOM < <(python3 -c '
import json,sys
m=json.load(open(sys.argv[1]))["map"]
print(m["file"], ",".join(str(x) for x in m["bbox"]), m.get("maxzoom",14))' "$REPO/regions/$REGION/region.json")
OUT="$ROOT/www/map/$FILE"
if [ -s "$OUT" ]; then echo "map: $FILE already present, skipping (delete it to rebuild)"; exit 0; fi

# 1. Normal route: download the ready-made map that GitHub builds for every region (.github/workflows/maps.yml).
MAPS_URL="${MAPS_URL:-https://github.com/ufjt78/doomsday/releases/download/maps}"
sum="$(curl -fsSL --retry 3 "$MAPS_URL/SHA256SUMS" 2>/dev/null | awk -v f="$FILE" '$2==f {print $1}')"
if [ -n "$sum" ]; then
  echo "map: downloading $FILE"
  mkdir -p "$ROOT/www/map"
  if curl -fL --retry 5 -C - -o "$OUT.part" "$MAPS_URL/$FILE" && echo "$sum  $OUT.part" | sha256sum -c - >/dev/null; then
    mv "$OUT.part" "$OUT"; chmod a+r "$OUT"; echo "map: done, $(du -h "$OUT" | cut -f1)"; exit 0
  fi
  rm -f "$OUT.part"
  echo "map: download failed or did not match its checksum; trying other ways"
fi

# 2. Optional: copy the map from another Doomsday on the network.
if [ -n "${MAP_FROM:-}" ]; then
  echo "map: copying $FILE from $MAP_FROM"
  mkdir -p "$ROOT/www/map"
  if curl -fL --retry 5 -C - -o "$OUT.part" "${MAP_FROM%/}/map/$FILE"; then
    mv "$OUT.part" "$OUT"; chmod a+r "$OUT"; echo "map: done, $(du -h "$OUT" | cut -f1)"; exit 0
  fi
  echo "map: could not copy from $MAP_FROM; trying to cut it here instead"
fi
# 3. Last resort: cut it here.
arch="$(uname -m)"
if [ -z "${SHA[$arch]:-}" ]; then
  echo "map: no pmtiles tool for $arch. Copy $FILE into $ROOT/www/map/ from a 64-bit machine (docs/REGIONS.md)."
  exit 0
fi
tool="/usr/local/lib/doomsday/pmtiles-$PMTILES_VERSION"
if [ ! -x "$tool" ]; then
  t="$(mktemp -d)"
  curl -fL --retry 5 -o "$t/p.tgz" "https://github.com/protomaps/go-pmtiles/releases/download/v$PMTILES_VERSION/go-pmtiles_${PMTILES_VERSION}_${ASSET[$arch]}.tar.gz"
  echo "${SHA[$arch]}  $t/p.tgz" | sha256sum -c - >/dev/null || { echo "map: pmtiles download failed its checksum"; rm -rf "$t"; exit 1; }
  tar -xzf "$t/p.tgz" -C "$t" pmtiles
  install -D -m 755 "$t/pmtiles" "$tool"
  rm -rf "$t"
fi
build="$(curl -fsSL --retry 3 https://build-metadata.protomaps.dev/builds.json | python3 -c 'import json,sys; print(sorted(b["key"] for b in json.load(sys.stdin))[-1])')"
echo "map: extracting $FILE (bbox $BBOX, zoom 0-$MAXZOOM) from Protomaps build $build"
mkdir -p "$ROOT/www/map"
"$tool" extract "https://build.protomaps.com/$build" "$OUT.part" --bbox="$BBOX" --maxzoom="$MAXZOOM"
mv "$OUT.part" "$OUT"
chmod a+r "$OUT"
echo "map: done, $(du -h "$OUT" | cut -f1)"
