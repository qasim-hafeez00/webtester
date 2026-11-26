#!/usr/bin/env bash
# D51 held-out runs on PrestaShop (harness v5.0.1, tag v5.0.1): faulty app, conditions interleaved per repetition
# (B0, B3v2, B4) x 5 (label psrep), then B4 x 5 on the clean twin (label psclean). Budget as Night 4 (run_queue:
# 4 workers, 190k tokens, 30 min). One app at a time (I19): Conduit and BookStack are taken down first.
# The fault state is set explicitly before each block, because after_reset.sh only starts an app that is down.
# Run through the sleep block: powershell -File scripts/queue_keepawake.ps1 -CmdFile logs/<queue>.cmd.txt
set -u
cd "$(dirname "$0")/.."
PY=.venv/Scripts/python
C=configs/prestashop.toml
FAULTY=(); for r in 1 2 3 4 5; do FAULTY+=("b0 $r psrep" "b3v2 $r psrep" "b4 $r psrep"); done
CLEAN=(); for r in 1 2 3 4 5; do CLEAN+=("b4 $r psclean"); done

$PY -m webtester --config configs/realworld.toml app down || true
$PY -m webtester --config configs/bookstack.toml app down || true
if [ "${SKIP_FAULTY:-0}" != 1 ]; then
  $PY -m webtester --config $C app up --faults all || exit 1
  CONFIG=$C FAULTS=all FIRST_WINDOW_NOW=1 MAX_DAYS=4 bash scripts/run_queue.sh "${FAULTY[@]}" || exit 1
fi
$PY -m webtester --config $C app up --faults "" || exit 1
# FAULTS=none: if after_reset ever has to restart the app, it stays clean (no fault id 'NONE' exists)
CONFIG=$C FAULTS=none FIRST_WINDOW_NOW=1 MAX_DAYS=4 bash scripts/run_queue.sh "${CLEAN[@]}" || exit 1
$PY -m webtester --config $C app down || true
echo "$(date '+%F %H:%M') held-out done"
