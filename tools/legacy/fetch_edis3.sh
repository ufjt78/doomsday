#!/bin/bash
cd /srv/www/garden/pdf || exit 1
for id in HS132 MG248 EP146 MG373; do
  f=${id}.pdf
  code=$(curl -sL -m 90 -A "Mozilla/5.0 (DoomsdayPi personal offline copy)" -o "$f" -w "%{http_code}" "https://edis.ifas.ufl.edu/publication/${id}/pdf")
  mag=$(head -c 4 "$f" 2>/dev/null)
  [ "$mag" != "%PDF" ] && rm -f "$f"
  echo "$id -> $code $mag $(pdfinfo $f 2>/dev/null | grep -E 'Title|Pages' | tr '\n' ' ')"
  sleep 2
done
ls -la; du -sh .
