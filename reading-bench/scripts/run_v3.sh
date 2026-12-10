#!/usr/bin/env bash
# Usage: scripts/run_v3.sh            all v3 readers
#        scripts/run_v3.sh <reader>   one reader, all repeats
# Resumable. Service errors: wait and resume, then retry each unresolved error (up to 3 rounds).
# Tool use, invalid-output stops and any other stop halt that reader only.
set -u
SET=v3
cd "$(dirname "$0")/.."
PY=/opt/anaconda3/envs/readbench/bin/python
LOG="runs/$SET/logs"
mkdir -p "$LOG"
note() { echo "$* $(date -u +%FT%TZ)" >> "$LOG/status.txt"; }
HALTED=" "

in_set() {
  "$PY" -c "import sys; from readbench.config import set_readers; sys.exit(0 if '$1' in [s.id for s in set_readers('$SET')] else 1)"
}

unresolved() {
  "$PY" - "$SET" "$1" <<'EOF'
import json, pathlib, sys
set_id, reader = sys.argv[1:]
path = pathlib.Path("runs") / set_id / f"{reader}.jsonl"
rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
retried = {row.get("retry_of") for row in rows}
for row in rows:
    if row.get("scored") and row.get("error") and not row.get("tool_used") and row["run_id"] not in retried:
        print(row["run_id"])
EOF
}

run() {  # run <reader> <repeats>
  local reader="$1" reps="$2" out="$LOG/$1.last" restarts=0 last
  case "$HALTED" in *" $reader "*) return;; esac
  while :; do
    if "$PY" -m readbench run --set "$SET" --reader "$reader" --scored --repeats "$reps" > "$out" 2>&1; then
      cat "$out" >> "$LOG/$reader.log"; return
    fi
    cat "$out" >> "$LOG/$reader.log"
    last=$(grep "Run stopped:" "$out" | tail -n 1)
    case "$last" in
      *"disallowed tool use"*|*"invalid output rate"*) note "$reader halted: $last"; HALTED="$HALTED$reader "; return;;
      "Run stopped: Reader $reader: "*) ;;
      *) note "$reader halted: ${last:-no stop message, see $reader.log}"; HALTED="$HALTED$reader "; return;;
    esac
    grep -q "valid=True" "$out" && restarts=0
    restarts=$((restarts + 1))
    if [ "$restarts" -gt 20 ]; then note "$reader gave up: 20 restarts without progress"; HALTED="$HALTED$reader "; return; fi
    note "$reader service error, restart $restarts: $last"
    sleep $(( restarts == 1 ? 300 : restarts == 2 ? 1800 : 3600 ))
  done
}

finish() {  # retry unresolved service errors, then record the end state
  local reader="$1" ids round id
  case "$HALTED" in *" $reader "*) return;; esac
  for round in 1 2 3; do
    ids=$(unresolved "$reader")
    [ -z "$ids" ] && break
    [ "$round" -gt 1 ] && sleep 1800
    for id in $ids; do
      "$PY" -m readbench run --set "$SET" --reader "$reader" --scored --retry-error "$id" >> "$LOG/$reader.log" 2>&1
    done
  done
  note "$reader finished; unresolved errors: $(unresolved "$reader" | wc -l | tr -d ' ')"
}

pair() {  # pair <v1 prompt reader> <tuned reader>: repeats interleaved, order alternating
  local r
  for r in 1 2 3; do
    if [ "$r" -eq 2 ]; then run "$2" "$r"; run "$1" "$r"; else run "$1" "$r"; run "$2" "$r"; fi
  done
  finish "$1"; finish "$2"
}

if [ "$#" -eq 1 ]; then
  note "$1 continuation started"
  for r in 1 2 3; do run "$1" "$r"; done
  finish "$1"
  note "$1 continuation done"
  exit 0
fi
for reader in brightness cnn_convnext cnn_convnext_min1 cnn_dinov3_convnext cnn_dinov3_vitl cnn_dinov3_sat; do
  if ! in_set "$reader"; then note "$reader not in set"; continue; fi
  if "$PY" -m readbench run --set "$SET" --reader "$reader" --scored >> "$LOG/$reader.log" 2>&1; then
    note "$reader finished; unresolved errors: 0"
  else
    note "$reader halted: see $reader.log"
  fi
done
( pair gpt61_sol_xhigh gpt61_sol_xhigh_tuned; pair gpt6_astra gpt6_astra_tuned ) &
( pair opus55_xhigh opus55_xhigh_tuned ) &
wait
note "all done"
