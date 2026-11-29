#!/usr/bin/env bash
# After the Crawljax queue (scripts/crawljax_queue.sh) ends with "crawljax queue done": (1) re-run Crawljax
# PrestaShop rep 2 (its first run shared the machine with the hand-check script, run_notes), (2) bring the shop up
# with no faults, reset it, and run the scripted hand checks HC1-HC10 (scripts/handchecks_ps.py), (3) take it down.
# One app at a time (I19); nothing runs beside a counted run. Started through Task Scheduler (task webtester-after).
set -u
cd "$(dirname "$0")/.."
PY=.venv/Scripts/python
CJLOG=logs/batch_queue_crawljax_2026-11-29.log
CFG=configs/prestashop.toml
alive() { powershell -NoProfile -Command "@(Get-CimInstance Win32_Process | Where-Object { \$_.Name -eq 'bash.exe' -and \$_.CommandLine -match 'crawljax_queue' }).Count" | tr -d '\r'; }

echo "$(date '+%F %H:%M') after-crawljax: waiting for the Crawljax queue"
while [ "$(alive)" != "0" ]; do sleep 60; done
if ! tail -3 "$CJLOG" | grep -q "crawljax queue done"; then
  echo "$(date '+%F %H:%M') Crawljax queue ended without 'crawljax queue done'; stopping (nothing touched)"
  exit 1
fi
for other in configs/bookstack.toml configs/realworld.toml; do $PY -m webtester --config "$other" app down || true; done

$PY -m webtester --config "$CFG" app up --faults all || { echo "app up (all faults) failed"; exit 1; }
for try in 1 2 3; do
  echo "=== $(date '+%F %H:%M') crawljax prestashop cjrep2 re-run (try $try) ==="
  $PY scripts/run_crawljax.py --config "$CFG" --label cjrep --rep 2 --browsers 4 --minutes 30 && break
done

$PY -m webtester --config "$CFG" app up --faults none || { echo "app up (no faults) failed"; exit 1; }
$PY -m webtester --config "$CFG" app reset || true
echo "=== $(date '+%F %H:%M') hand checks HC1-HC10 on the clean shop ==="
PYTHONIOENCODING=utf-8 $PY scripts/handchecks_ps.py
$PY -m webtester --config "$CFG" app down || true
echo "$(date '+%F %H:%M') after-crawljax done"
