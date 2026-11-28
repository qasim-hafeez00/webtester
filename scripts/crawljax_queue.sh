#!/usr/bin/env bash
# External baseline K7 (D70, D70a): Crawljax x 5 per app at the B0 budget (4 browsers, 30 min, all faults on), one app
# at a time (I19): PrestaShop (held-out comparison) first, then BookStack, then Conduit. Starts only after the held-out
# queue (scripts/heldout.sh) has ended with "held-out done"; if that queue ended any other way, it stops and touches
# nothing. A rep with a healthy summary is skipped; an unhealthy one is retried up to twice (no LLM, so no quota wait).
# Started through Windows Task Scheduler (task webtester-crawljax, I105).
set -u
cd "$(dirname "$0")/.."
PY=.venv/Scripts/python
HELDOUT_LOG=logs/batch_queue_heldout_2026-11-27.log
running() { powershell -NoProfile -Command "@(Get-CimInstance Win32_Process | Where-Object { \$_.Name -eq 'bash.exe' -and \$_.CommandLine -match 'heldout\.sh|run_queue\.sh' }).Count" | tr -d '\r'; }

echo "$(date '+%F %H:%M') crawljax queue: waiting for the held-out queue"
while [ "$(running)" != "0" ]; do sleep 60; done
if ! tail -5 "$HELDOUT_LOG" | grep -q "held-out done"; then
  echo "$(date '+%F %H:%M') held-out queue ended without 'held-out done'; crawljax queue stops (nothing touched)"
  exit 1
fi

healthy() {  # healthy <app> <rep>
  $PY -c "
import json, sys
from pathlib import Path
ok = any(json.loads((r / 'summary.json').read_text(encoding='utf-8')).get('health', {}).get('ok')
         for r in Path('runs').glob('*_$1_crawljax_n4_cjrep$2') if (r / 'summary.json').exists())
sys.exit(0 if ok else 1)"
}

ALL="configs/prestashop.toml:prestashop configs/bookstack.toml:bookstack configs/realworld.toml:realworld"
for pair in $ALL; do
  cfg=${pair%%:*} app=${pair##*:}
  for other in $ALL; do [ "${other%%:*}" != "$cfg" ] && $PY -m webtester --config "${other%%:*}" app down || true; done
  $PY -m webtester --config "$cfg" app up --faults all || { echo "$(date '+%F %H:%M') $app: app up failed"; exit 1; }
  for rep in 1 2 3 4 5; do
    for try in 1 2 3; do
      healthy "$app" "$rep" && break
      echo "=== $(date '+%F %H:%M') crawljax $app cjrep$rep (try $try) ==="
      $PY scripts/run_crawljax.py --config "$cfg" --label cjrep --rep "$rep" --browsers 4 --minutes 30
    done
  done
  $PY -m webtester --config "$cfg" app down || true
done
echo "$(date '+%F %H:%M') crawljax queue done"
