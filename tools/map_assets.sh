#!/bin/bash
set -e
D="${1:-/srv/www/map}"
mkdir -p $D/lib $D/glyphs $D/sprites
cd $D/lib
curl -fsSL -o maplibre-gl.js  https://cdn.jsdelivr.net/npm/maplibre-gl@5/dist/maplibre-gl.js
curl -fsSL -o maplibre-gl.css https://cdn.jsdelivr.net/npm/maplibre-gl@5/dist/maplibre-gl.css
curl -fsSL -o pmtiles.js      https://cdn.jsdelivr.net/npm/pmtiles@4/dist/pmtiles.js
curl -fsSL -o basemaps.js     https://cdn.jsdelivr.net/npm/@protomaps/basemaps@5/dist/basemaps.js
for f in "Noto Sans Regular" "Noto Sans Medium" "Noto Sans Italic"; do
  mkdir -p "$D/glyphs/$f"
  for r in 0-255 256-511 8192-8447; do
    curl -fsSL -o "$D/glyphs/$f/$r.pbf" "https://protomaps.github.io/basemaps-assets/fonts/${f// /%20}/$r.pbf"
  done
done
for s in light.json light.png light@2x.json light@2x.png; do
  curl -fsSL -o "$D/sprites/$s" "https://protomaps.github.io/basemaps-assets/sprites/v4/$s"
done
ls -la $D/lib; du -sh $D/glyphs $D/sprites
