#!/bin/bash
set -e
cd /srv/kiwix
rm -f library.xml
for f in zim/*.zim; do kiwix-manage library.xml add "$f"; done
chown ufjt78:ufjt78 library.xml
systemctl restart kiwix
sleep 4
echo "books in library: $(grep -c '<book ' library.xml)"
curl -s -o /dev/null -w "kiwix via nginx: %{http_code}\n" http://127.0.0.1/kiwix/
for n in phet_en_all wikipedia_en-simple_all ncase.me; do
  printf "%s: " "$n"; curl -s "http://127.0.0.1/kiwix/catalog/v2/entries?q=$n&count=1" | grep -o '<title>[^<]*' | head -n 2 | tr '\n' ' '; echo
done
df -h /srv | tail -n 1
