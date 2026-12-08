#!/bin/bash
# Doomsday one-command installer. Run on a fresh Raspberry Pi OS Lite install:
#
#   curl -fsSL https://raw.githubusercontent.com/ufjt78/doomsday/main/install.sh | sudo bash
#
# or, from a checkout of this repo:  sudo ./install.sh
#
# Optional settings, passed as environment variables (all have defaults):
#   AP_SSID=Doomsday-2  TIER=lite|full  DOOMSDAY_HOSTNAME=doomsday  TIMEZONE=America/New_York  WIFI_COUNTRY=US
#   (the hostname defaults to the one you set in Raspberry Pi Imager)
#   FORGET_SETUP_WIFI=1   forget the Wi-Fi used during setup (for a device you give away)
#   NO_LOCK=1             leave the root filesystem writable at the end
#   DOOMSDAY_REPO=<git url>  DOOMSDAY_BRANCH=main
# Example:  curl -fsSL .../install.sh | sudo AP_SSID=Doomsday-2 FORGET_SETUP_WIFI=1 bash
#
# The build runs in the background as the systemd unit "doomsday-build", so it survives a dropped SSH session.
# Watch it with:  journalctl -fu doomsday-build      Re-run this command at any time to resume.
set -euo pipefail

REPO_URL="${DOOMSDAY_REPO:-https://github.com/ufjt78/doomsday.git}"
BRANCH="${DOOMSDAY_BRANCH:-main}"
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
  if [ -d "$DEST/.git" ]; then git -C "$DEST" pull --ff-only; else git clone --depth 1 -b "$BRANCH" "$REPO_URL" "$DEST"; fi
fi
cd "$DEST"

# ---- settings: config/device.env (created once from the example, then only updated by env vars) --
cfg=config/device.env
setcfg() { if grep -q "^$1=" "$cfg"; then sed -i "s|^$1=.*|$1=\"$2\"|" "$cfg"; else echo "$1=\"$2\"" >> "$cfg"; fi; }
if [ ! -f "$cfg" ]; then
  cp config/device.env.example "$cfg"
  setcfg HOSTNAME "$(hostname)"      # keep the name chosen in Raspberry Pi Imager
fi
[ -z "${DOOMSDAY_HOSTNAME:-}" ] || setcfg HOSTNAME "$DOOMSDAY_HOSTNAME"
for k in AP_SSID AP_CHANNEL TIER TIMEZONE WIFI_COUNTRY FORGET_SETUP_WIFI CONTENT_ROOT; do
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
