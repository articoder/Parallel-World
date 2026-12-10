#!/bin/zsh
# Run inside the authorised screen session. Keep exit status and logs durable.
set -uo pipefail
cd /Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR=/tmp/readbench-diagnostic-matplotlib
export XDG_CACHE_HOME=/tmp/readbench-diagnostic-cache
mkdir -p diagnostics/2026-11-13/logs
/usr/bin/caffeinate -i /opt/anaconda3/envs/readbench/bin/python -u diagnostics/2026-11-13/pipeline.py > diagnostics/2026-11-13/logs/pipeline.log 2>&1
run_exit=$?
/opt/anaconda3/envs/readbench/bin/python diagnostics/2026-11-13/report.py >> diagnostics/2026-11-13/logs/pipeline.log 2>&1
print -r -- "$run_exit" > diagnostics/2026-11-13/logs/exit-code.txt
exit "$run_exit"
