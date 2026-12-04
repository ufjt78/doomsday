#!/bin/bash
mkdir -p /srv/www/local/pdf /srv/www/radio && cd /srv/www/local/pdf || exit 1
get() {  # name url
  code=$(curl -sL -m 120 -A "Mozilla/5.0 (DoomsdayPi personal offline copy)" -o "$1" -w "%{http_code}" "$2")
  mag=$(head -c 4 "$1" 2>/dev/null)
  if [ "$mag" != "%PDF" ]; then rm -f "$1"; fi
  echo "$1 -> $code magic=[$mag] $( [ -f "$1" ] && stat -c %s "$1" ) bytes $( [ -f "$1" ] && pdfinfo "$1" 2>/dev/null | awk '/^Pages/{print $2" pages"}')"
}
get prepare-seminole-disaster-guide-2023.pdf "https://www.seminolecountyfl.gov/docs/default-source/pdf/2023-prepare-seminole-disaster-guide---website-version.pdf"
get special-needs-disaster-guide.pdf "https://www.seminolecountyfl.gov/core/fileparse.php/4367/urlt/SpecialNeedsDisasterGuide.pdf"
get what-to-expect-at-a-shelter.pdf "https://www.seminolecountyfl.gov/core/fileparse.php/4529/urlt/What-to-Expect-at-a-Shelter-Brochure.pdf"
for f in *.pdf; do echo "== $f"; pdftotext -l 1 "$f" - 2>/dev/null | grep -v '^\s*$' | head -n 3 | cut -c1-100; done
