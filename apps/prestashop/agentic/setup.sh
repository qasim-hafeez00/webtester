#!/bin/bash
# One-shot setup (seed-loader service, D52): benchmark seed + their customer (as seed-loader.sh and create_user.php),
# our worker accounts, then the snapshot that reset.sh restores. Idempotent: does nothing when the snapshot exists.
set -euo pipefail
SNAP=/agentic/snap/snapshot.sql
echo "[setup] waiting for the installed shop"
until curl -s -H "Host: 127.0.0.1:4400" http://webapp:80 2>/dev/null | grep -q "Ecommerce software by PrestaShop"; do sleep 5; done
# D52c: every later start restores the snapshot (as BookStack's setup does), so each start begins clean and this
# one-shot service runs long enough for `docker compose wait` (app up) to see it; exiting at once made `wait` fail.
if [ -s "$SNAP" ]; then echo "[setup] snapshot exists: restoring it"; bash /agentic/bin/reset.sh; echo "[setup] ready"; exit 0; fi
echo "[setup] benchmark seed (seed.sql, YYYY-MM-DD -> yesterday, as their seed-loader.sh)"
YESTERDAY=$(date -d 'yesterday' +%Y-%m-%d)
sed "s/YYYY-MM-DD/$YESTERDAY/g" /agentic/environment/seed.sql | mysql -h db -u root -proot prestashop
echo "[setup] benchmark customer (their create_user.php)"
php /var/www/html/tools/create_user.php
echo "[setup] worker accounts"
php /agentic/bin/create_workers.php
rm -rf /var/www/html/var/cache/prod/* /var/www/html/var/cache/dev/* 2>/dev/null || true
mkdir -p /agentic/snap
mysqldump -h db -u root -proot --single-transaction --skip-comments prestashop > "$SNAP.tmp" && mv "$SNAP.tmp" "$SNAP"
echo "[setup] snapshot $(du -h "$SNAP" | cut -f1) done"
