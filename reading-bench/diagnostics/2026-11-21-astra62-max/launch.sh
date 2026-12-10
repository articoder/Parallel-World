#!/bin/zsh
set -uo pipefail
cd /Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR=/tmp/readbench-astra62-max-matplotlib
export XDG_CACHE_HOME=/tmp/readbench-astra62-max-cache
run_folder=diagnostics/2026-11-21-astra62-max
mkdir -p "$run_folder/logs"
/usr/bin/caffeinate -i /opt/anaconda3/envs/readbench/bin/python -u "$run_folder/experiment.py" run >> "$run_folder/logs/pipeline.log" 2>&1
run_exit=$?
/opt/anaconda3/envs/readbench/bin/python "$run_folder/experiment.py" report >> "$run_folder/logs/pipeline.log" 2>&1
/opt/anaconda3/envs/readbench/bin/python "$run_folder/experiment.py" audit >> "$run_folder/logs/pipeline.log" 2>&1
audit_exit=$?
print -r -- "$run_exit" > "$run_folder/logs/exit-code.txt"
print -r -- "$audit_exit" > "$run_folder/logs/audit-exit-code.txt"
exit "$run_exit"
