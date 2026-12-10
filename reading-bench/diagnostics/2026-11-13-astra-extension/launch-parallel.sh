#!/bin/zsh
set -uo pipefail
cd /Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR=/tmp/readbench-astra-extension-matplotlib
export XDG_CACHE_HOME=/tmp/readbench-astra-extension-cache
mkdir -p diagnostics/2026-11-13-astra-extension/logs
/usr/bin/caffeinate -i /opt/anaconda3/envs/readbench/bin/python -u diagnostics/2026-11-13-astra-extension/parallel.py run >> diagnostics/2026-11-13-astra-extension/logs/parallel.log 2>&1
run_exit=$?
/opt/anaconda3/envs/readbench/bin/python diagnostics/2026-11-13-astra-extension/parallel.py report >> diagnostics/2026-11-13-astra-extension/logs/parallel.log 2>&1
print -r -- "$run_exit" > diagnostics/2026-11-13-astra-extension/logs/parallel-exit-code.txt
exit "$run_exit"
