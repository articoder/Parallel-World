#!/usr/bin/env bash
# Usage: SKIP="reader ..." scripts/run_scored.sh <set> [reader]
# Resumable. Service errors: wait and resume, then retry each unresolved error (up to 3 rounds).
# Tool use, invalid-output stops and any other stop halt that reader only.
set -u
SET="$1"
SKIP="${SKIP:-}"
cd "$(dirname "$0")/.."
PY=/opt/anaconda3/envs/readbench/bin/python
LOG="runs/$SET/logs"
mkdir -p "$LOG"
note() { echo "$* $(date -u +%FT%TZ)" >> "$LOG/status.txt"; }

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

run() {
  local reader="$1" out="$LOG/$1.last" restarts=0 last ids round id
  case " $SKIP " in *" $reader "*) note "$reader skipped"; return;; esac
  while :; do
    if "$PY" -m readbench run --set "$SET" --reader "$reader" --scored > "$out" 2>&1; then
      cat "$out" >> "$LOG/$reader.log"; break
    fi
    cat "$out" >> "$LOG/$reader.log"
    last=$(grep "Run stopped:" "$out" | tail -n 1)
    case "$last" in
      *"disallowed tool use"*|*"invalid output rate"*) note "$reader halted: $last"; return;;
      "Run stopped: Reader $reader: "*) ;;
      *) note "$reader halted: ${last:-no stop message, see $reader.log}"; return;;
    esac
    grep -q "valid=True" "$out" && restarts=0
    restarts=$((restarts + 1))
    if [ "$restarts" -gt 20 ]; then note "$reader gave up: 20 restarts without progress"; return; fi
    note "$reader service error, restart $restarts: $last"
    sleep $(( restarts == 1 ? 300 : restarts == 2 ? 1800 : 3600 ))
  done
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

if [ "$#" -eq 2 ]; then
  note "$2 continuation started"
  run "$2"
else
  run brightness
  run cnn_convnext
  ( run gpt61_sol; run gpt6_astra ) &
  ( run opus55 ) &
  ( run gemini38_flash ) &
  wait
fi
note "all done"
