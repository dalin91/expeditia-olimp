#!/bin/sh
# Reînnoiește certificatul Tailscale folosit în LAN (rulează săptămânal din crontab; tailscale cert reînnoiește doar când e cazul).
docker exec tailscale tailscale cert --cert-file /var/lib/tailscale/lan-certs/ts.crt --key-file /var/lib/tailscale/lan-certs/ts.key pi5-1.tail813aa2.ts.net >/dev/null 2>&1 \
  && docker exec lan-https nginx -s reload
