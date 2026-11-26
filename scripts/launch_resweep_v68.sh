#!/usr/bin/env bash
# D68, D68a: the v5.0.1 lock re-measurement (v5.0 + the I98 fix + per-role start page and login), same procedure as v66 (D64), started detached (I48)
cd "$(dirname "$0")/.." && VER=v68 bash scripts/resweep_lock.sh > logs/experiments/v5dev/resweep_v68.log 2>&1
