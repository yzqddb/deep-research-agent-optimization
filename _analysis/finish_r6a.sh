#!/usr/bin/env bash
# Auto-finish the r6a confirmation arm: wait for its runner, convert the raw jsonl into the
# judge's report tree, then judge it (chunk_size 8, workers 1, resumable slices) and finally
# print the paired verdict table.
#
# Design notes (why this script exists at all):
#   * r6a is the second-subset confirmation of the only SIGNED result (r6 vs base6c +0.0616).
#     It runs the r6 tree on the analysis6 subset, so it pairs against base6a -- a matched
#     reference that already exists on exactly those tasks.  One arm instead of two.
#   * The completion predicate is a SUCCESS COUNT, never a line in a shared append-only log:
#     "grep -q done $LOG" fired in one minute during the r5/r6 round because a previous idle
#     run had already written "done" (RUNBOOK #66).
#   * Judging goes through judge_resume.sh, because a bare run_evaluation.py appends only after
#     every idx is done -- an interrupted run leaves zero rows.
#   * The judge is globally serialised (single endpoint, --max_workers 1): wait_lock() first.
set -u

B=$(cd "$(dirname "$0")/.." && pwd)
A="$B/_analysis"
PY="$B/ms-agent/venv/bin/python"
BENCH=$(ls -d "$B"/DeepResearch*/* 2>/dev/null | head -1)
RES="$B/ms-agent/ms-agent/eval/dr_bench/results"
ARM=r6a
MODEL=ms_deepresearch_v2_r6a
RAW="$RES/raw_data/$MODEL.jsonl"
SRC="$BENCH/report_${ARM}/${MODEL}"
OUT="result_${MODEL}.jsonl"
LOG="$B/_pilot/finish_r6a.log"

say() { echo "[r6a $(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

ok_rows() {  # count SUCCESSFUL rows; an error row is not a judgement
  [ -s "$1" ] || { echo 0; return; }
  "$PY" - "$1" <<'EOF'
import json, sys
ok = 0
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    d = json.loads(line)
    r = d.get("result")
    if isinstance(r, dict) and r.get("error"):
        continue
    ok += 1
print(ok)
EOF
}

raw_rows() {  # count raw rows; wc -l undercounts by one while the last line is unfinished
  "$PY" - "$1" <<'EOF'
import sys
try:
    print(sum(1 for _ in open(sys.argv[1], encoding="utf-8")))
except FileNotFoundError:
    print(0)
EOF
}

wait_lock() {
  while pgrep -f 'run_evaluation[.]py' > /dev/null 2>&1; do
    say "a judge is running; waiting for the global judge lock"
    sleep 120
  done
}

say "start (log $LOG)"

# ---- 1. wait for the generation round -----------------------------------------------
for _ in $(seq 1 240); do
  rows=$(raw_rows "$RAW")
  live=$(pgrep -af 'dr_bench_runner[.]py' 2>/dev/null | grep -c "model_name $MODEL" || true)
  say "raw=$rows live_runners=$live"
  if [ "$rows" -ge 1 ] && [ "$live" -eq 0 ]; then
    break
  fi
  sleep 60
done

rows=$(raw_rows "$RAW")
say "generation finished with $rows raw rows"
if [ "$rows" -lt 1 ]; then
  say "FATAL: no raw rows -- refusing to convert (exit code is not evidence)"
  exit 1
fi

# ---- 2. convert raw -> report tree ---------------------------------------------------
cd "$BENCH" || exit 1
mkdir -p "$SRC"
"$PY" convert_dr_output.py --input "$RAW" --tasks tasks_and_rubrics.jsonl \
  --output_dir "$SRC" >> "$LOG" 2>&1
need=$(ls "$SRC"/idx-*.md 2>/dev/null | wc -l | tr -d ' ')
say "converted: $need report file(s) in $SRC"
if [ "$need" -lt 1 ]; then
  say "FATAL: conversion produced no idx-*.md"
  exit 1
fi

# ---- 3. judge (resumable slices, global lock) ----------------------------------------
wait_lock
have=$(ok_rows "$OUT")
if [ "$have" -ge "$need" ]; then
  say "already judged: $have/$need ok rows"
else
  say "judging $need report file(s); $have ok rows so far"
  bash "$A/judge_resume.sh" "$SRC" "$OUT" 6 1 >> "$LOG" 2>&1
  say "after judging: $(ok_rows "$OUT")/$need ok rows"
fi

# ---- 4. paired verdicts --------------------------------------------------------------
say "verdicts:"
"$PY" "$A/arm_verdicts.py" --json "$A/results/arm_verdicts.json" 2>&1 \
  | tee -a "$LOG" | grep -E "r6a|r6 |base6a|base6c|SIGNED|within noise|floor" || true
say "done"
