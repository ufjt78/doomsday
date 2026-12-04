#!/bin/bash
set -e
# Quiet nginx so RAM-backed logs stay small (no access log; errors still logged).
if ! grep -q "access_log off" /etc/nginx/nginx.conf; then
  sed -i 's#^\(\s*\)access_log /var/log/nginx/access.log;#\1access_log off;#' /etc/nginx/nginx.conf
fi
nginx -t
systemctl is-enabled kiwix nginx doomsday-net avahi-daemon ssh
# Turn on the root overlay (all changes live in RAM and vanish at reboot).
raspi-config nonint enable_overlayfs
grep -o "overlayroot=tmpfs" /boot/firmware/cmdline.txt
grep -c access_log /etc/nginx/nginx.conf
echo RO_PREP_DONE
