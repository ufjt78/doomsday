#!/bin/bash
# Doomsday provisioner. Run as root on a fresh Raspberry Pi OS Lite card.
#
#   sudo ./provision/provision.sh install  --profile pi3       # software, services, hotspot
#   sudo ./provision/provision.sh content                      # download + verify content for TIER
#   sudo ./provision/provision.sh finalize                     # kiwix library, search index, self-test
#   sudo ./provision/provision.sh lock                         # turn on the read-only root (reboot after)
#
#   sudo ./provision/provision.sh all      --profile pi3       # install + content + finalize
#
# Most people should use ./install.sh instead, which picks the profile and runs everything.
# Every step is safe to re-run.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
CMD="${1:-help}"; shift || true
PROFILE_NAME=""
while [ $# -gt 0 ]; do
  case "$1" in
    --profile) PROFILE_NAME="$2"; shift 2 ;;
    --config)  CONFIG_FILE="$2"; shift 2 ;;
    *) echo "unknown option: $1"; exit 2 ;;
  esac
done
CONFIG_FILE="${CONFIG_FILE:-$REPO/config/device.env}"

say()  { printf '\n== %s\n' "$*"; mkdir -p /run/doomsday 2>/dev/null && printf '%s\n' "$*" > /run/doomsday/stage 2>/dev/null || true; }
die()  { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
[ "$(id -u)" = 0 ] || die "run as root (sudo)"
[ "$CMD" != help ] || { sed -n '2,14p' "$0"; exit 0; }

# ---- load config and profile ------------------------------------------------
[ -f "$CONFIG_FILE" ] || die "missing $CONFIG_FILE (copy config/device.env.example and edit it)"
# shellcheck disable=SC1090
. "$CONFIG_FILE"
if [ -z "$PROFILE_NAME" ] && [ -f /etc/doomsday/profile ]; then PROFILE_NAME="$(cat /etc/doomsday/profile)"; fi
[ -n "$PROFILE_NAME" ] || die "pass --profile (pi3 or pi4)"
[ -f "$REPO/profiles/$PROFILE_NAME.env" ] || die "unknown profile: $PROFILE_NAME"
# shellcheck disable=SC1090
. "$REPO/profiles/$PROFILE_NAME.env"
: "${CONTENT_ROOT:=/srv}" "${TIER:=full}" "${AP_CHANNEL:=6}" "${AP_SSID:=Doomsday}"
: "${HOSTNAME:=doomsday}" "${WIFI_COUNTRY:=US}" "${TIMEZONE:=UTC}"
[ -n "${REGION:-}" ] || die "set REGION in $CONFIG_FILE (one of: $(ls "$REPO/regions" | tr '\n' ' '))"
[ -f "$REPO/regions/$REGION/region.json" ] || die "unknown REGION=$REGION (have: $(ls "$REPO/regions" | tr '\n' ' '))"

mkdir -p /etc/doomsday
echo "$PROFILE_NAME" > /etc/doomsday/profile
echo "$REGION" > /etc/doomsday/region

# ---- install ----------------------------------------------------------------
do_install() {
  say "Profile: $PROFILE ($MODELS) -- $OS_NOTE"
  arch="$(uname -m)"
  [ "$arch" = "$EXPECT_ARCH" ] || echo "WARNING: this profile expects $EXPECT_ARCH but this system is $arch"

  say "Packages"
  export DEBIAN_FRONTEND=noninteractive
  DEBIAN_FRONTEND=noninteractive dpkg --configure -a --force-confold || true   # finish an upgrade cut off by a reboot
  apt-get update -y
  apt-get install -y nginx aria2 jq rsync curl unzip python3 avahi-daemon poppler-utils network-manager iw

  say "Kiwix"
  if [ -n "${KIWIX_BIN_DIR:-}" ]; then
    install -m 755 "$KIWIX_BIN_DIR/kiwix-serve"  /usr/local/bin/kiwix-serve
    install -m 755 "$KIWIX_BIN_DIR/kiwix-manage" /usr/local/bin/kiwix-manage
  elif [ "$KIWIX_SOURCE" = apt ]; then
    apt-get install -y kiwix-tools
  elif [ "$KIWIX_SOURCE" = release ]; then
    # Official Kiwix build, pinned by version and checked against the sha256 recorded in the profile.
    if ! kiwix-serve --version 2>/dev/null | grep -q "$KIWIX_RELEASE_VERSION"; then
      t="$(mktemp -d)"
      curl -fL --retry 5 -o "$t/kiwix.tar.gz" "$KIWIX_RELEASE_URL"
      echo "$KIWIX_RELEASE_SHA256  $t/kiwix.tar.gz" | sha256sum -c - || die "kiwix download failed its checksum"
      tar -xzf "$t/kiwix.tar.gz" -C "$t"
      install -m 755 "$t"/kiwix-tools_*/kiwix-serve  /usr/local/bin/kiwix-serve
      install -m 755 "$t"/kiwix-tools_*/kiwix-manage /usr/local/bin/kiwix-manage
      rm -rf "$t"
    fi
  else
    die "unknown KIWIX_SOURCE=$KIWIX_SOURCE"
  fi
  # Prove kiwix-serve really runs on this CPU before downloading any content: start it, fetch a page, stop it.
  kiwix-serve --version >/dev/null 2>&1 || die "kiwix-serve does not run on this CPU (use a Pi 3 or Pi 4 with 64-bit Pi OS)"
  t="$(mktemp -d)"; echo '<library version="20110515"></library>' > "$t/library.xml"
  kiwix-serve --port 8099 --address 127.0.0.1 --library "$t/library.xml" > "$t/log" 2>&1 & kpid=$!
  ok=0; for _ in $(seq 1 30); do sleep 1; curl -fs -o /dev/null http://127.0.0.1:8099/ && { ok=1; break; }; done
  kill "$kpid" 2>/dev/null || true; wait "$kpid" 2>/dev/null || true
  [ "$ok" = 1 ] || { cat "$t/log"; rm -rf "$t"; die "kiwix-serve started but did not serve a page on this CPU (use a Pi 3 or Pi 4 with 64-bit Pi OS)"; }
  rm -rf "$t"; echo "kiwix-serve works on this CPU"

  say "System user and directories"
  id doomsday >/dev/null 2>&1 || useradd --system --home-dir /var/lib/doomsday --create-home --shell /usr/sbin/nologin doomsday
  mkdir -p "$CONTENT_ROOT"/{www,kiwix/zim,persist/docs}
  chown -R doomsday:doomsday "$CONTENT_ROOT/kiwix" "$CONTENT_ROOT/persist"

  say "Code and configuration"
  install -d /usr/local/lib/doomsday
  install -m 644 "$REPO"/src/lib/doomsday/*.py /usr/local/lib/doomsday/
  install -m 755 "$REPO"/src/sbin/* /usr/local/sbin/
  install -m 644 "$REPO"/src/systemd/*.service /etc/systemd/system/
  install -m 644 "$REPO"/src/systemd/*.timer /etc/systemd/system/
  install -m 440 "$REPO"/src/sudoers/doomsday-docs /etc/sudoers.d/doomsday-docs
  visudo -cf /etc/sudoers.d/doomsday-docs >/dev/null || { rm -f /etc/sudoers.d/doomsday-docs; die "sudoers file invalid"; }
  install -m 644 "$REPO"/src/nginx/doomsday.site /etc/nginx/sites-available/doomsday
  install -m 644 "$REPO"/src/nginx/doomsday-docs-map.conf /etc/nginx/conf.d/doomsday-docs.conf
  ln -sf /etc/nginx/sites-available/doomsday /etc/nginx/sites-enabled/doomsday
  rm -f /etc/nginx/sites-enabled/default
  # Quiet logs (they live in RAM when the root is read-only) and size workers to the model.
  sed -i 's#^\(\s*\)access_log /var/log/nginx/access.log;#\1access_log off;#' /etc/nginx/nginx.conf
  [ "${NGINX_WORKERS:-auto}" = auto ] || sed -i "s/^worker_processes .*/worker_processes ${NGINX_WORKERS};/" /etc/nginx/nginx.conf
  install -d /etc/NetworkManager/dnsmasq-shared.d
  install -m 644 "$REPO"/src/networkmanager/dnsmasq-doomsday.conf /etc/NetworkManager/dnsmasq-shared.d/doomsday.conf

  say "Runtime settings"
  install -d /etc/systemd/system/doomsday-web.service.d
  printf '[Service]\nMemoryMax=%s\n' "$WEB_MEMORY_MAX" > /etc/systemd/system/doomsday-web.service.d/profile.conf

  say "Pages ($REGION)"
  rsync -a --exclude 'docs/files' "$REPO"/src/www/ "$CONTENT_ROOT/www/"
  python3 -I "$REPO/tools/render_region.py" --repo "$REPO" --region "$REGION" --www "$CONTENT_ROOT/www"
  chown -R root:root "$CONTENT_ROOT/www"; chmod -R a+rX "$CONTENT_ROOT/www"

  say "Identity and radio"
  hostnamectl set-hostname "$HOSTNAME" || true
  timedatectl set-timezone "$TIMEZONE" || true
  raspi-config nonint do_wifi_country "$WIFI_COUNTRY" || true
  rfkill unblock wifi || true

  say "Hardware watchdog"
  # If the system freezes (a Pi under heavy Wi-Fi traffic can), the Pi's watchdog resets it within
  # 15 seconds instead of hanging until someone pulls the plug. Builds and updates resume after a reboot.
  mkdir -p /etc/systemd/system.conf.d
  printf '[Manager]\nRuntimeWatchdogSec=15\nRebootWatchdogSec=2min\n' > /etc/systemd/system.conf.d/doomsday-watchdog.conf
  systemctl daemon-reexec || true

  say "Wi-Fi power saving off"
  # The Pi's Wi-Fi power saving causes dropouts under long, heavy transfers (and slow hotspot replies).
  mkdir -p /etc/NetworkManager/conf.d
  printf '[connection]\nwifi.powersave=2\n' > /etc/NetworkManager/conf.d/doomsday-wifi-powersave.conf
  iw dev wlan0 set power_save off 2>/dev/null || true

  say "Hotspot profile"
  nmcli con delete doomsday-ap >/dev/null 2>&1 || true
  nmcli con add type wifi ifname wlan0 con-name doomsday-ap autoconnect no ssid "$AP_SSID" \
    mode ap 802-11-wireless.band "${AP_BAND:-bg}" 802-11-wireless.channel "$AP_CHANNEL" 802-11-wireless.powersave 2 \
    ipv4.method shared ipv4.addresses 10.42.0.1/24 ipv6.method disabled >/dev/null
  if [ -n "${HOME_WIFI_SSID:-}" ]; then
    nmcli con delete doomsday-home >/dev/null 2>&1 || true
    nmcli con add type wifi ifname wlan0 con-name doomsday-home ssid "$HOME_WIFI_SSID" \
      wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$HOME_WIFI_PSK" autoconnect yes >/dev/null
  fi

  say "Services"
  systemctl daemon-reload
  nginx -t
  systemctl enable nginx doomsday-net doomsday-web kiwix avahi-daemon ssh doomsday-update
  systemctl enable --now doomsday-netwatch.timer
  systemctl restart nginx doomsday-web
  echo "install done. Next: provision.sh content"
}

# ---- content ----------------------------------------------------------------
do_content() {
  say "Downloading $TIER content into $CONTENT_ROOT (resumable; safe to stop and re-run)"
  # A few failed downloads should not stop the build; re-running the installer later fetches what is missing.
  DOOMSDAY_DL_CONN="${DL_CONN:-4}" DOOMSDAY_DL_LIMIT="${DL_LIMIT:-0}" \
  python3 "$REPO/tools/fetch_content.py" --root "$CONTENT_ROOT" --tier "$TIER" \
    --manifest "$REPO/content/manifest.json" --manifest "$REPO/regions/$REGION/manifest.json" ||
    echo "WARNING: some downloads failed (listed above). The build continues; run the install command again later to fetch them."
  say "Page data (manual list, audiobook list)"
  install -d "$CONTENT_ROOT/www/ref" "$CONTENT_ROOT/www/audio"
  [ ! -f "$REPO/content/ref-manifest.json" ] || install -m 644 "$REPO/content/ref-manifest.json" "$CONTENT_ROOT/www/ref/manifest.json"
  [ ! -f "$REPO/content/audio-books.json" ]  || install -m 644 "$REPO/content/audio-books.json"  "$CONTENT_ROOT/www/audio/books.json"
  say "Field guide ($REGION) and map"
  bash "$REPO/tools/build_guide.sh" "$CONTENT_ROOT" "$REPO" "$REGION"
  bash "$REPO/tools/map_assets.sh" "$CONTENT_ROOT/www/map"
  MAP_FROM="${MAP_FROM:-}" bash "$REPO/tools/make_map.sh" "$CONTENT_ROOT" "$REPO" "$REGION" || echo "WARNING: map not built; see docs/REGIONS.md"
  chown -R doomsday:doomsday "$CONTENT_ROOT/kiwix"
  chmod -R a+rX "$CONTENT_ROOT/www"
}

# ---- finalize ---------------------------------------------------------------
do_finalize() {
  say "Kiwix library"
  cd "$CONTENT_ROOT/kiwix"
  rm -f library.xml
  shopt -s nullglob
  for f in zim/*.zim; do
    kiwix-manage library.xml add "$f" || echo "WARNING: Kiwix could not read $f (damaged?); skipped. Re-run the installer to fetch it again."
  done
  chown doomsday:doomsday library.xml
  systemctl restart kiwix
  say "Search index"
  if [ "$INDEX_ON_DEVICE" = 1 ]; then
    /usr/local/sbin/doomsday-reindex
  elif [ -f "$REPO/content/index.db" ]; then
    install -d -o doomsday -g doomsday "$CONTENT_ROOT/persist"
    install -m 644 -o doomsday -g doomsday "$REPO/content/index.db" "$CONTENT_ROOT/persist/index.db"
  else
    echo "WARNING: no prebuilt content/index.db. Build one on a faster Pi (doomsday-reindex) and copy it here."
  fi
  say "Self-test"
  bash "$REPO/tests/selftest.sh" || true
}

# ---- lock -------------------------------------------------------------------
do_lock() {
  if [ "${FORGET_SETUP_WIFI:-0}" = 1 ]; then
    say "Forgetting the Wi-Fi networks used during setup (SSH over Wi-Fi will stop working)"
    nmcli -t -f NAME,TYPE con show | awk -F: '$2=="802-11-wireless" && $1 !~ /^doomsday-/ {print $1}' | while read -r c; do
      nmcli con delete "$c" || true
    done
    rm -f /etc/netplan/*wlan0*.yaml 2>/dev/null || true
  fi
  say "Enabling read-only root (takes effect after reboot)"
  raspi-config nonint enable_overlayfs
  echo "Reboot now:  sudo reboot"
  echo "To change anything later: sudo raspi-config nonint disable_overlayfs, reboot, edit, enable again, reboot."
}

case "$CMD" in
  install)  do_install ;;
  content)  do_content ;;
  finalize) do_finalize ;;
  lock)     do_lock ;;
  all)      do_install; do_content; do_finalize ;;
  *) die "unknown command: $CMD (install | content | finalize | lock | all)" ;;
esac
