#!/bin/bash
# Puts this website on the game's droplet (Caddy; see Caddyfile). Pushing the repo does NOT update
# the live site once the domain points at the droplet: this does.
#   server/deploy.sh          the pages
#   server/deploy.sh config   the pages and Caddy's settings (reloaded)
set -euo pipefail
HOST=root@134.199.202.88
cd "$(dirname "$0")"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
python3 build.py "$TMP/site"
chmod -R u=rwX,go=rX "$TMP/site"
rsync -rlpt --delete "$TMP/site/" "$HOST:/var/www/pokerposse/"
if [ "${1:-}" = config ]; then
	rsync -t Caddyfile "$HOST:/etc/caddy/Caddyfile"
	rsync -t live.caddy "$HOST:/etc/caddy/live/site.caddy"
	ssh "$HOST" 'caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 && systemctl reload caddy' || { echo "Caddy refused the settings; the old ones still run."; exit 1; }
fi
echo "Website is on the droplet."
