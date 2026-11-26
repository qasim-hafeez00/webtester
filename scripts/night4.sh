#!/usr/bin/env bash
# Night 4 (harness v5.0, tag v5.0, D64): b4 x 5 on Conduit (label h5rep), then on BookStack (bs5rep), same budget as
# Nights 1-3 (4 workers, 190k tokens, 30 min). One app at a time (I19). Development numbers (D55): both apps were
# tuned on; PrestaShop (held-out) waits for the signed D51 pre-registration.
# Run through the sleep block: powershell -File scripts/queue_keepawake.ps1 -CmdFile logs/batch_queue_n4_2026-11-03.cmd.txt
set -u
cd "$(dirname "$0")/.."
PY=.venv/Scripts/python
items() { for r in 1 2 3 4 5; do echo "b4 $r $1"; done; }
mapfile -t CONDUIT < <(items h5rep)
mapfile -t BOOKSTACK < <(items bs5rep)

if [ "${SKIP_CONDUIT:-0}" != 1 ]; then
  $PY -m webtester --config configs/bookstack.toml app down || true
  CONFIG=configs/realworld.toml FIRST_WINDOW_NOW=1 MAX_DAYS=3 bash scripts/run_queue.sh "${CONDUIT[@]}" || exit 1
  $PY -m webtester --config configs/realworld.toml app down || true
fi
CONFIG=configs/bookstack.toml FAULTS=all FIRST_WINDOW_NOW=1 MAX_DAYS=3 bash scripts/run_queue.sh "${BOOKSTACK[@]}" || exit 1
echo "$(date '+%F %H:%M') night 4 done"
