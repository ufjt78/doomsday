#!/bin/bash
# Prepares the open hotspot profile, captive-portal DNS and nginx probe handling. Does NOT switch Wi-Fi now.
set -e
install -m 755 /home/ufjt78/build/doomsday-net /usr/local/sbin/doomsday-net

nmcli con delete doomsday-ap 2>/dev/null || true
nmcli con add type wifi ifname wlan0 con-name doomsday-ap autoconnect no ssid Doomsday \
  mode ap 802-11-wireless.band bg 802-11-wireless.channel 6 802-11-wireless.powersave 2 \
  ipv4.method shared ipv4.addresses 10.42.0.1/24 ipv6.method disabled >/dev/null

mkdir -p /etc/NetworkManager/dnsmasq-shared.d
cat >/etc/NetworkManager/dnsmasq-shared.d/doomsday.conf <<'EOF'
# Captive portal: every name resolves to the Pi so any web address opens Doomsday.
address=/#/10.42.0.1
EOF

cat >/etc/systemd/system/doomsday-net.service <<'EOF'
[Unit]
Description=Doomsday Wi-Fi mode (home Wi-Fi if present, otherwise open hotspot)
After=NetworkManager.service
Wants=NetworkManager.service
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/doomsday-net auto
[Install]
WantedBy=multi-user.target
EOF

python3 -I - <<'PY'
p = "/etc/nginx/sites-available/doomsday"
s = open(p).read()
probe = ('    location ~ ^/(generate_204|gen_204|hotspot-detect\\.html|library/test/success\\.html|'
         'ncsi\\.txt|connecttest\\.txt|success\\.txt|canonical\\.html)$ { return 302 http://10.42.0.1/; }\n')
if "generate_204" not in s:
    s = s.replace("    location / {", probe + "    location / {")
open(p, "w").write(s)
PY
nginx -t
systemctl reload nginx
systemctl daemon-reload
systemctl enable doomsday-net.service
iw reg get | head -n 3
nmcli -t -f NAME,TYPE con show
