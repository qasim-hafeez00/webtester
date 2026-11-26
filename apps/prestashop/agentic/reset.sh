#!/bin/bash
# Reset between runs and before every gate replay (D52): restore the setup snapshot, clear the shop's caches.
#   docker compose exec -T webapp bash /agentic/bin/reset.sh
set -uo pipefail
SNAP=/agentic/snap/snapshot.sql
for _ in $(seq 1 120); do [ -s "$SNAP" ] && break; sleep 1; done
[ -s "$SNAP" ] || { echo "setup has not finished (no snapshot)" >&2; exit 1; }
mysql -h db -u root -proot prestashop < "$SNAP" || exit 1
rm -rf /var/www/html/var/cache/prod/* 2>/dev/null || true
