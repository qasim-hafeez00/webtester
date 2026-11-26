#!/bin/bash
# Reset between runs and before every gate replay (D52): restore the setup snapshot, clear the shop's caches.
#   docker compose exec -T webapp bash /agentic/bin/reset.sh
set -uo pipefail
SNAP=/agentic/snap/snapshot.sql
for _ in $(seq 1 120); do [ -s "$SNAP" ] && break; sleep 1; done
[ -s "$SNAP" ] || { echo "setup has not finished (no snapshot)" >&2; exit 1; }
mysql -h db -u root -proot prestashop < "$SNAP" || exit 1
# D52b: the code cache (var/cache/prod) is kept: shop data lives in the database, and clearing the cache made the
# first page after a reset take 5-9 s (over the harness's 4 s navigation timeout). Warm both entry pages instead.
curl -s -o /dev/null -m 60 -H "Host: 127.0.0.1:4400" http://localhost:80/ || true
curl -s -o /dev/null -m 60 -H "Host: 127.0.0.1:4400" "http://localhost:80/webtestpilot/index.php?controller=AdminLogin" || true
