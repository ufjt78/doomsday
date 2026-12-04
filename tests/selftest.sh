#!/bin/bash
# Doomsday self-test: pages, services, search, upload round-trip. Exit code 0 = everything passed.
# Usage: tests/selftest.sh [base-url]     (default http://127.0.0.1)
BASE="${1:-http://127.0.0.1}"
fail=0
ok()   { printf '  ok    %s\n' "$*"; }
bad()  { printf '  FAIL  %s\n' "$*"; fail=1; }

echo "Services"
for s in nginx kiwix doomsday-web; do
  systemctl is-active --quiet "$s" && ok "$s active" || bad "$s not active"
done

echo "Pages"
for p in / /search/ /docs/ /ref/ /solar/ /food/ /radio/ /local/ /garden/ /guide/ /map/ /audio/ /kiwix/; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$BASE$p")
  [ "$code" = 200 ] && ok "$p" || bad "$p -> $code"
done

echo "Search"
n=$(curl -s "$BASE/search/api?q=water&scope=local" | grep -o '"url"' | wc -l)
[ "$n" -gt 0 ] && ok "local search returns $n hits" || bad "local search returned nothing (index missing?)"
k=$(curl -s "$BASE/search/api?q=water&scope=kiwix&k=practical" | grep -o '"url"' | wc -l)
[ "$k" -gt 0 ] && ok "library search returns $k hits" || bad "library search returned nothing"

echo "Upload round-trip"
if [ -n "${DOOMSDAY_TEST_PIN-}" ] || grep -q 'DOOMSDAY_NO_PIN=1' /etc/doomsday/runtime.env 2>/dev/null; then
  t=$(mktemp); echo "selftest $(date +%s)" > "$t"
  r=$(curl -s -X PUT -H "X-PIN: ${DOOMSDAY_TEST_PIN-}" --data-binary @"$t" "$BASE/docs/api/upload?name=selftest.txt")
  case "$r" in *'"ok": true'*) ok "upload";; *) bad "upload: $r";; esac
  sleep 1
  [ "$(curl -s -o /dev/null -w '%{http_code}' "$BASE/docs/files/selftest.txt")" = 200 ] && ok "served back" || bad "uploaded file not served"
  r=$(curl -s -X POST -H 'Content-Type: application/json' -H "X-PIN: ${DOOMSDAY_TEST_PIN-}" -d '{"name":"selftest.txt"}' "$BASE/docs/api/delete")
  case "$r" in *'"ok": true'*) ok "delete";; *) bad "delete: $r";; esac
  rm -f "$t"
else
  echo "  skip  (uploads need a PIN: set DOOMSDAY_TEST_PIN=<pin> to test them)"
fi

echo "Storage"
if mountpoint -q /media/root-ro; then
  mount | grep ' /media/root-ro ' | grep -q '(ro' && ok "lower filesystem is read-only (locked)" || bad "lower filesystem is WRITABLE after a test"
else
  echo "  info  root is not in read-only mode (run provision.sh lock when finished)"
fi
df -h / | tail -1 | awk '{print "  info  card " $5 " used, " $4 " free"}'

[ "$fail" = 0 ] && echo "ALL PASSED" || echo "SOME CHECKS FAILED"
exit "$fail"
