#!/bin/zsh
set -uo pipefail
cd /Users/jiajiezhang/Documents/MeDoraH_Collection/parallel-worlds/reading-bench
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR=/tmp/readbench-hydrogen-matplotlib
export XDG_CACHE_HOME=/tmp/readbench-hydrogen-cache
folder=diagnostics/2026-11-14-hydrogen-extension
python=/opt/anaconda3/envs/readbench/bin/python
mkdir -p "$folder/logs"
/usr/bin/caffeinate -i "$python" -u "$folder/extension.py" run >> "$folder/logs/pipeline.log" 2>&1
code=$?
print -r -- "$code" > "$folder/logs/exit-code.txt"
exit "$code"
