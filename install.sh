#!/bin/bash
# Doomsday one-command installer. Run on a fresh Raspberry Pi OS Lite install:
#
#   curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo bash
#
# or, from a checkout of this repo:  sudo ./install.sh
#
# It asks which state's pack to install (or pass REGION=TN). Packs live in regions/.
#
# Optional settings, passed as environment variables (all have defaults):
#   REGION=FL|TN|...  the state pack (asked for if not given)
#   AP_SSID=Doomsday-2  TIER=lite|full  DOOMSDAY_HOSTNAME=doomsday  TIMEZONE=America/New_York  WIFI_COUNTRY=US
#   (the hostname defaults to the one you set in Raspberry Pi Imager)
#   FORGET_SETUP_WIFI=1   forget the Wi-Fi used during setup (for a device you give away)
#   NO_LOCK=1             leave the root filesystem writable at the end
#   MAP_FROM=http://192.168.1.20   fallback: copy the state map from another Doomsday if the GitHub download fails
#   DOOMSDAY_REPO=<git url>  DOOMSDAY_BRANCH=<tag or branch> (default: the newest release tag)
# Example:  curl -fsSL .../install.sh | sudo REGION=TN AP_SSID=Doomsday-2 FORGET_SETUP_WIFI=1 bash
#
# The build runs in the background as the systemd unit "doomsday-build", so it survives a dropped SSH session.
# Watch it with:  journalctl -fu doomsday-build      Re-run this command at any time to resume.
set -euo pipefail

REPO_URL="${DOOMSDAY_REPO:-https://github.com/ufjt78/doomsday.git}"
BRANCH="${DOOMSDAY_BRANCH:-}"
DEST=/opt/doomsday

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
[ "$(id -u)" = 0 ] || die "run with sudo"

# ---- which Pi is this? ------------------------------------------------------------------------
model="$(tr -d '\0' < /proc/device-tree/model 2>/dev/null || echo unknown)"
case "$model" in
  *"Zero 2"*)                 profile=pi3 ;;
  *"Pi Zero"*|*"Model B Rev"*|*"Model B Plus"*|*"Model A"*|*"Compute Module Rev"*) profile=pi-zero ;;
  *"Pi 3"*)                   profile=pi3 ;;
  *"Pi 4"*|*"Pi 400"*|*"Pi 5"*|*"Compute Module 4"*|*"Compute Module 5"*) profile=pi4 ;;
  *) die "unrecognised board: $model" ;;
esac
profile="${DOOMSDAY_PROFILE:-$profile}"
echo "Board: $model  ->  profile: $profile"

# ---- get the code ----------------------------------------------------------------------------
here="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ -n "$here" ] && [ -f "$here/provision/provision.sh" ]; then
  DEST="$here"
else
  command -v git >/dev/null || { apt-get update -y && apt-get install -y git; }
  # Install the newest release unless told otherwise, so half-finished work on main never ships.
  [ -n "$BRANCH" ] || BRANCH="$(git ls-remote --tags --refs --sort=-v:refname "$REPO_URL" 'v*' | head -1 | sed 's#.*refs/tags/##')"
  [ -n "$BRANCH" ] || BRANCH=main
  if [ -d "$DEST/.git" ]; then
    git -C "$DEST" fetch --depth 1 origin "$BRANCH" && git -C "$DEST" checkout -f FETCH_HEAD
  else
    git clone --depth 1 -b "$BRANCH" "$REPO_URL" "$DEST"
  fi
  echo "Doomsday $(cat "$DEST/VERSION") ($BRANCH)"
fi
cd "$DEST"

# ---- settings: config/device.env (created once from the example, then only updated by env vars) --
cfg=config/device.env
setcfg() { if grep -q "^$1=" "$cfg"; then sed -i "s|^$1=.*|$1=\"$2\"|" "$cfg"; else echo "$1=\"$2\"" >> "$cfg"; fi; }
new_cfg=0
if [ ! -f "$cfg" ]; then
  cp config/device.env.example "$cfg"; new_cfg=1
  setcfg HOSTNAME "$(hostname)"      # keep the name chosen in Raspberry Pi Imager
fi

# ---- which state? ----------------------------------------------------------------------------
regions="$(ls regions)"
cur="$(sed -n 's/^REGION="\{0,1\}\([A-Z]*\).*/\1/p' "$cfg")"
if [ -z "${REGION:-}" ] && [ -z "$cur" ]; then
  [ -r /dev/tty ] || die "pass REGION=<one of: $(echo $regions)>"
  echo "Which state pack? Available:"
  for r in $regions; do printf '  %s  %s\n' "$r" "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "regions/$r/region.json")"; done
  read -rp "Type the code (for example TN): " REGION </dev/tty
  REGION="$(echo "$REGION" | tr a-z A-Z)"
fi
REGION="${REGION:-$cur}"
[ -f "regions/$REGION/region.json" ] || die "unknown region '$REGION' (have: $(echo $regions))"
setcfg REGION "$REGION"
# A new device takes the state's time zone unless TIMEZONE was given.
if [ "$new_cfg" = 1 ] && [ -z "${TIMEZONE:-}" ]; then
  setcfg TIMEZONE "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["timezone"])' "regions/$REGION/region.json")"
fi
echo "Region: $REGION"
[ -z "${DOOMSDAY_HOSTNAME:-}" ] || setcfg HOSTNAME "$DOOMSDAY_HOSTNAME"
for k in AP_SSID AP_CHANNEL TIER TIMEZONE WIFI_COUNTRY FORGET_SETUP_WIFI CONTENT_ROOT MAP_FROM; do
  v="${!k-}"; [ -z "$v" ] || setcfg "$k" "$v"
done
chmod 600 "$cfg"

# ---- run the build in the background --------------------------------------------------------
lock_step="lock"; [ "${NO_LOCK:-0}" = 1 ] && lock_step=""
systemctl reset-failed doomsday-build 2>/dev/null || true
systemctl stop doomsday-build 2>/dev/null || true
systemd-run --unit=doomsday-build --description="Doomsday build" --collect \
  /bin/bash -c "set -e; bash '$DEST/provision/provision.sh' all --profile '$profile'; ${lock_step:+bash '$DEST/provision/provision.sh' lock; echo 'BUILD COMPLETE. Reboot to finish: sudo reboot'}"

cat <<MSG

The build is running in the background. It downloads tens of GB, so expect many hours (overnight or longer
on a Pi Zero). It is safe to close SSH. To watch it:

    journalctl -fu doomsday-build

If it stops (power cut, network drop), run the same install command again; it resumes where it left off.
When the log says BUILD COMPLETE, reboot.
MSG
