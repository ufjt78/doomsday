#!/bin/bash
# Integrity check: zimcheck -C (checksum) on every ZIM, smallest first.
cd /srv/kiwix/zim || exit 1
for f in $(ls -Sr *.zim); do
  if zimcheck -C "$f" >/tmp/zc.out 2>&1; then echo "OK   $f"; else echo "BAD  $f"; tail -n 3 /tmp/zc.out; fi
done
echo VERIFY_ALL_FINISHED
