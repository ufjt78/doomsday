#!/bin/bash
# Build the field guide (data.json + Wikimedia Commons photos with credits) under <content root>/www/guide.
# The guide text lives in tools/legacy/guide_data.py. Needs internet access.
set -e
ROOT="${1:-/srv}"
[ "$ROOT" = /srv ] || { echo "build_guide.py currently writes to /srv/www/guide only"; exit 1; }
D="$(cd "$(dirname "$0")" && pwd)/legacy"
mkdir -p /srv/www/guide/img
[ -f /srv/www/guide/data.json ] || echo '[]' > /srv/www/guide/data.json
cd "$D" && python3 build_guide.py
