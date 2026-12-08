#!/bin/bash
# Cut the offline map for a region out of the newest Protomaps world build.
#   make_map.sh <content root> <repo> <REGION>
#
# Uses the official go-pmtiles tool (pinned version, checksum-verified) and reads only the parts of the
# world file it needs, so it downloads roughly the size of the result (a few hundred MB per state).
# go-pmtiles has no build for ARMv6 (Pi Zero / Pi 1). On those, copy the map file from any 64-bit Pi
# or Linux PC that has run this script (see docs/REGIONS.md). The map page says so if it is missing.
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
