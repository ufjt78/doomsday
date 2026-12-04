#!/bin/bash
# Fetch UF/IFAS EDIS publications unchanged (CC BY-NC-ND / educational reuse with credit).
mkdir -p /srv/www/garden/pdf && cd /srv/www/garden/pdf || exit 1
for id in VH021 HS1215 EP472 NG005 VH036 VH037 HS1423 HS1424 HS1425 HS1387 HS1420; do
  f=${id}.pdf
  code=$(curl -sL -m 90 -A "Mozilla/5.0 (DoomsdayPi personal offline copy)" -o "$f" -w "%{http_code} %{content_type}" "https://edis.ifas.ufl.edu/publication/${id}/pdf")
  mag=$(head -c 4 "$f" 2>/dev/null)
  echo "$id -> $code magic=[$mag] $(stat -c %s "$f") bytes"
  if [ "$mag" != "%PDF" ]; then rm -f "$f"; fi
  sleep 2
done
ls -la
which pdftotext pdfinfo
