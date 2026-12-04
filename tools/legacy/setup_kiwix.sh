#!/bin/bash
# Build the Kiwix library and serve it on 127.0.0.1:8080 behind nginx at /kiwix/
set -e
cd /srv/kiwix
rm -f library.xml
for f in zim/*.zim; do kiwix-manage library.xml add "$f"; done
chown ufjt78:ufjt78 library.xml
cat >/etc/systemd/system/kiwix.service <<'EOF'
[Unit]
Description=Kiwix offline library
After=network.target
[Service]
User=ufjt78
ExecStart=/usr/bin/kiwix-serve --library --address=127.0.0.1 --port=8080 --urlRootLocation=/kiwix --nolibrarybutton /srv/kiwix/library.xml
Restart=on-failure
[Install]
WantedBy=multi-user.target
EOF
cat >/etc/nginx/sites-available/doomsday <<'EOF'
server {
    listen 80 default_server;
    server_name _;
    root /srv/www;
    index index.html;
    location /kiwix/ {
        proxy_pass http://127.0.0.1:8080/kiwix/;
        proxy_set_header Host $host;
    }
    location / { try_files $uri $uri/ =404; }
}
EOF
mkdir -p /srv/www
[ -f /srv/www/index.html ] || echo '<h1>Doomsday</h1><a href="/kiwix/">Library</a>' >/srv/www/index.html
chown -R ufjt78:ufjt78 /srv/www
ln -sf /etc/nginx/sites-available/doomsday /etc/nginx/sites-enabled/doomsday
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl daemon-reload
systemctl enable --now kiwix nginx
systemctl reload nginx
sleep 3
curl -s -o /dev/null -w "kiwix via nginx: %{http_code}\n" http://127.0.0.1/kiwix/
free -m | sed -n 2p
