#!/bin/bash
cd /srv/www/garden/pdf || exit 1
rm -f HS1387.pdf HS1420.pdf HS1423.pdf HS1424.pdf HS1425.pdf NG005.pdf
for id in EP453 EP451 EP452 EP629 EP624 EP617; do
  f=${id}.pdf
  code=$(curl -sL -m 90 -A "Mozilla/5.0 (DoomsdayPi personal offline copy)" -o "$f" -w "%{http_code}" "https://edis.ifas.ufl.edu/publication/${id}/pdf")
  mag=$(head -c 4 "$f" 2>/dev/null)
  [ "$mag" != "%PDF" ] && rm -f "$f"
  echo "$id -> $code $mag"
  sleep 2
done
bash /home/ufjt78/build/pdf_titles.sh
du -sh .
