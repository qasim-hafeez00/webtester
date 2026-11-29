#!/usr/bin/env bash
# After the Crawljax queue (scripts/crawljax_queue.sh) ends with "crawljax queue done" (D70c):
#   1. rebuild the Crawljax runner with the page-source fix (BookStack's option:... attributes) and its image;
#   2. BookStack: a 3-minute smoke crawl must reach >= 10 states, then reps 1-5 (the first five ended at 1 state);
#   3. PrestaShop rep 2 again (its first run shared the machine with the hand-check script, run_notes);
#   4. the clean shop, reset, scripted hand checks HC1-HC10 (scripts/handchecks_ps.py); then the shop goes down.
# A rep counts as done when a run of it is healthy and not marked invalid in run_notes.toml. One app at a time
# (I19); nothing runs beside a counted run. Started through Task Scheduler (task webtester-after).
set -u
cd "$(dirname "$0")/.."
ROOT=$(pwd)
PY=.venv/Scripts/python
CJLOG=logs/batch_queue_crawljax_2026-11-29.log
alive() { powershell -NoProfile -Command "@(Get-CimInstance Win32_Process | Where-Object { \$_.Name -eq 'bash.exe' -and \$_.CommandLine -match 'crawljax_queue' }).Count" | tr -d '\r'; }
done_rep() {  # done_rep <app> <rep>: a healthy run not marked invalid
  $PY -c "
import json, sys, tomllib
from pathlib import Path
notes = tomllib.loads(Path('logs/experiments/run_notes.toml').read_text(encoding='utf-8'))
ok = any(json.loads((r / 'summary.json').read_text(encoding='utf-8')).get('health', {}).get('ok')
         and notes.get(r.name, {}).get('status') != 'invalid'
         for r in Path('runs').glob('*_$1_crawljax_n4_cjrep$2') if (r / 'summary.json').exists())
sys.exit(0 if ok else 1)"
}
reps() {  # reps <config> <app> <rep...>
  local cfg=$1 app=$2; shift 2
  for rep in "$@"; do
    for try in 1 2 3; do
      done_rep "$app" "$rep" && break
      echo "=== $(date '+%F %H:%M') crawljax $app cjrep$rep (try $try) ==="
      $PY scripts/run_crawljax.py --config "$cfg" --label cjrep --rep "$rep" --browsers 4 --minutes 30
    done
  done
}

echo "$(date '+%F %H:%M') after-crawljax: waiting for the Crawljax queue"
while [ "$(alive)" != "0" ]; do sleep 60; done
if ! tail -3 "$CJLOG" | grep -q "crawljax queue done"; then
  echo "$(date '+%F %H:%M') Crawljax queue ended without 'crawljax queue done'; stopping (nothing touched)"
  exit 1
fi

echo "=== $(date '+%F %H:%M') rebuild the Crawljax runner (D70c)"
cd baselines/crawljax
MSYS_NO_PATHCONV=1 docker run --rm -v wt-m2:/root/.m2 -v "$(cygpath -w "$PWD")":/b -w /b maven:3.9-eclipse-temurin-17 \
  mvn -B -q package -DskipTests -Djavacpp.platform=linux-x86_64 || { echo "maven build failed"; exit 1; }
OUT_DIR="$(cygpath -w "$ROOT/logs")" INJECT_DIR="$(cygpath -w "$ROOT/logs")" docker compose build crawler \
  || { echo "image build failed"; exit 1; }
cd "$ROOT"

for other in configs/prestashop.toml configs/realworld.toml; do $PY -m webtester --config "$other" app down || true; done
$PY -m webtester --config configs/bookstack.toml app up --faults all || { echo "bookstack app up failed"; exit 1; }
echo "=== $(date '+%F %H:%M') BookStack smoke crawl (3 min)"
$PY scripts/run_crawljax.py --config configs/bookstack.toml --label cjsmoke --rep 1 --browsers 4 --minutes 3
smoke=$(ls -td runs/*_bookstack_crawljax_n4_cjsmoke1 | head -1)
$PY -c "import json,sys; s=json.load(open('$smoke/summary.json')); print('smoke states', s['states']); sys.exit(0 if (s['states'] or 0) >= 10 else 1)" \
  || { echo "BookStack smoke crawl still broken; stopping"; exit 1; }
reps configs/bookstack.toml bookstack 1 2 3 4 5
$PY -m webtester --config configs/bookstack.toml app down || true

$PY -m webtester --config configs/prestashop.toml app up --faults all || { echo "prestashop app up failed"; exit 1; }
reps configs/prestashop.toml prestashop 2

$PY -m webtester --config configs/prestashop.toml app up --faults none || { echo "clean app up failed"; exit 1; }
$PY -m webtester --config configs/prestashop.toml app reset || true
echo "=== $(date '+%F %H:%M') hand checks HC1-HC10 on the clean shop"
PYTHONIOENCODING=utf-8 $PY scripts/handchecks_ps.py
$PY -m webtester --config configs/prestashop.toml app down || true
echo "$(date '+%F %H:%M') after-crawljax done"
