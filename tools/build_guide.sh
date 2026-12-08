#!/bin/bash
# Build the field guide (data.json + Wikimedia Commons photos with credits) for a region.
#   build_guide.sh <content root> <repo> <REGION>
# Needs internet. Photos already downloaded are reused, so re-running is cheap.
set -e
ROOT="${1:-/srv}"; REPO="${2:?repo}"; REGION="${3:?region}"
OUT="$ROOT/www/guide"
mkdir -p "$OUT/img"
# A guide built for another region is thrown away (its entries would not match).
if [ -f "$OUT/.region" ] && [ "$(cat "$OUT/.region")" != "$REGION" ]; then rm -f "$OUT/data.json" "$OUT"/img/*; fi
[ -f "$OUT/data.json" ] || echo '[]' > "$OUT/data.json"
python3 -I "$REPO/tools/legacy/build_guide.py" "$REPO/regions/$REGION/guide.py" "$OUT"
echo "$REGION" > "$OUT/.region"
