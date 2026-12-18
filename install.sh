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
# Watch it with:  doomsday-progress   (or journalctl -fu doomsday-build)   Re-run this command at any time to resume.
set -euo pipefail

REPO_URL="${DOOMSDAY_REPO:-https://github.com/ufjt78/doomsday.git}"
BRANCH="${DOOMSDAY_BRANCH:-}"
DEST=/opt/doomsday

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
[ "$(id -u)" = 0 ] || die "run with sudo"

# ---- which Pi is this? ------------------------------------------------------------------------
model="$(tr -d '\0' < /proc/device-tree/model 2>/dev/null || echo unknown)"
case "$model" in
  *"Pi 3 Model"*)                                profile=pi3 ;;
  *"Pi 4 Model"*|*"Pi 400"*)                     profile=pi4 ;;
  *) [ -n "${DOOMSDAY_PROFILE:-}" ] || die "this board is not supported: $model
Doomsday builds on a Raspberry Pi 3 B / 3 B+ or a Pi 4 (64-bit Raspberry Pi OS Lite).
The Pi Zero W was tried and is too slow and unstable for the download and build." ;;
esac
profile="${DOOMSDAY_PROFILE:-$profile}"
echo "Board: $model  ->  profile: $profile"

# ---- get the code ----------------------------------------------------------------------------
here="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ -n "$here" ] && [ -f "$here/provision/provision.sh" ] && [ ! -d "$here/.git" ]; then
  DEST="$here"                       # a plain copy (no git): use it as it is
else
  # Run from a git checkout (e.g. /opt/doomsday/install.sh): update that checkout to the newest release.
  if [ -n "$here" ] && [ -d "$here/.git" ]; then DEST="$here"; fi
  git config --global --add safe.directory "$DEST" 2>/dev/null || true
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
# A real (not transient) service, so a reboot or power cut in the middle of a long build resumes by itself.
# The service removes itself when the build finishes. Its log is kept on disk (persistent journal).
lock_step="lock"; [ "${NO_LOCK:-0}" = 1 ] && lock_step=""
mkdir -p /var/log/journal /etc/systemd/journald.conf.d
printf '[Journal]\nStorage=persistent\nSystemMaxUse=50M\n' > /etc/systemd/journald.conf.d/doomsday.conf
systemctl restart systemd-journald 2>/dev/null || true
systemctl stop doomsday-build 2>/dev/null || true
cat > /usr/local/sbin/doomsday-build <<EOS
#!/bin/bash
set -e
echo "Doomsday build: \$(cat '$DEST/VERSION'), profile $profile"
bash '$DEST/provision/provision.sh' all --profile '$profile'
${lock_step:+bash '$DEST/provision/provision.sh' lock}
systemctl disable doomsday-build.service >/dev/null 2>&1 || true
rm -f /etc/systemd/system/doomsday-build.service
echo 'BUILD COMPLETE. Reboot to finish: sudo reboot'
EOS
chmod 755 /usr/local/sbin/doomsday-build
cat > /etc/systemd/system/doomsday-build.service <<EOS
[Unit]
Description=Doomsday build (resumes after a reboot until it finishes)
Wants=network-online.target
After=network-online.target NetworkManager.service
# Give up after 20 failed tries in a day (a permanent error should not loop forever).
StartLimitIntervalSec=1d
StartLimitBurst=20
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/doomsday-build
TimeoutStartSec=infinity
Restart=on-failure
RestartSec=5min
[Install]
WantedBy=multi-user.target
EOS
systemctl daemon-reload
systemctl enable doomsday-build.service >/dev/null 2>&1
systemctl reset-failed doomsday-build 2>/dev/null || true
systemctl start --no-block doomsday-build

cat <<MSG

The build is running in the background. It downloads tens of GB, so expect many hours (overnight or longer
on a Pi 3). It is safe to close SSH. To watch it:

    doomsday-progress                 one live status line (Ctrl+C stops watching, not the build)
    journalctl -fu doomsday-build     the full log, one line per step and per file

If the Pi reboots or loses power, the build carries on by itself when it starts up again. If it fails
(a network outage, say), it retries every 5 minutes. You can also run the same install command again.
When the log says BUILD COMPLETE, reboot.
MSG
