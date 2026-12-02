#!/usr/bin/env bash
# Auto-finish the r7 full-set arm: wait for generation, convert the raw jsonl into the
# judge's report tree, judge it (chunk_size 8, workers 1, resumable slices), then print the
# paired verdicts against the SAME-PROTOCOL reference baseline_cs8.
#
# Why r7 exists: it is the full-set test of the project's only signed lead -- r6's assertion
# worklist with the prose-extraction extension DISABLED, because the single-variable
# head-to-head `r6 vs r5` = -0.0383 SIGNED says the extension hurt.  Judging it against
# baseline_cs8 (the baseline re-judged at chunk_size 8) removes the section-77 protocol
# confound from the delta.
#
# Design notes carried over from finish_r6a.sh, and the one that differs:
#   * The completion predicate is a SUCCESS COUNT, never a line in a shared append-only log
#     ("grep -q done $LOG" once fired a minute into a round because an earlier idle run had
#     already written "done").
#   * Judging goes through judge_resume.sh, because a bare run_evaluation.py appends only
#     after every idx is done -- an interrupted run leaves zero rows.
#   * The judge is globally serialised (single endpoint, --max_workers 1): wait_lock() first.
#   * DIFFERENT: a full-set arm rarely finishes in one sitting (the runner dies when the
#     search key's quota does, and the machine may shut down).  So the wait loop breaks on
#       (a) rows >= 132, (b) a stop file the operator writes, or (c) 20 minutes with no
#       runner and no new row -- and then judges what exists.  A partial arm is still a
#       valid paired delta, just at a smaller n; it is never silently called complete.
#
#   launch: setsid nohup bash _analysis/finish_r7.sh >> _pilot/finish_r7.out 2>&1 &
set -u

B=$(cd "$(dirname "$0")/.." && pwd)
A="$B/_analysis"
PY="$B/ms-agent/venv/bin/python"
BENCH=$(ls -d "$B"/DeepResearch*/* 2>/dev/null | head -1)
RES="$B/ms-agent/ms-agent/eval/dr_bench/results"
ARM=r7
MODEL=ms_deepresearch_v2_r7
N=132
RAW="$RES/raw_data/$MODEL.jsonl"
SRC="$BENCH/report_${ARM}/${MODEL}"
OUT="result_${MODEL}.jsonl"
LOG="$B/_pilot/finish_r7.log"
STOP="$B/_pilot/${ARM}_generation.stop"

say() { echo "[$ARM $(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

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

raw_rows() {  # wc -l undercounts by one while the last line is unfinished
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

say "start (log $LOG, bench ${BENCH##*/})"

# ---- 1. wait for the generation round -------------------------------------------------
stall=0; prev=-1
for _ in $(seq 1 1080); do
  rows=$(raw_rows "$RAW")
  live=$(pgrep -af 'dr_bench_runner[.]py' 2>/dev/null | grep -c "model_name $MODEL" || true)
  say "raw=$rows/$N live_runners=$live"
  if [ "$rows" -ge "$N" ]; then say "generation complete ($rows/$N)"; break; fi
  if [ -f "$STOP" ]; then say "stop file present -- judging what exists ($rows/$N)"; break; fi
  if [ "$live" -eq 0 ] && [ "$rows" -eq "$prev" ]; then stall=$((stall+1)); else stall=0; fi
  if [ "$stall" -ge 20 ]; then
    say "generation stalled at $rows/$N for 20 min with no runner -- judging what exists"
    break
  fi
  prev=$rows
  sleep 60
done

rows=$(raw_rows "$RAW")
if [ "$rows" -lt 1 ]; then
  say "FATAL: no raw rows after the wait -- refusing to convert (exit code is not evidence)"
  exit 1
fi
[ "$rows" -ge "$N" ] || say "NOTE: partial arm -- judging $rows/$N tasks; report the n, never the full-set number"

# ---- 2. convert raw -> report tree ----------------------------------------------------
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

# ---- 3. judge (resumable slices, global lock) -----------------------------------------
wait_lock
have=$(ok_rows "$OUT")
if [ "$have" -ge "$need" ]; then
  say "already judged: $have/$need ok rows"
else
  say "judging $need report file(s); $have ok rows so far"
  bash "$A/judge_resume.sh" "$SRC" "$OUT" 6 1 >> "$LOG" 2>&1
  say "after judging: $(ok_rows "$OUT")/$need ok rows"
fi

# ---- 4. paired verdicts, boot 4000 (the CLI default of 2000 flips CI endpoints) --------
say "verdicts (boot 4000):"
"$PY" "$A/arm_verdicts.py" --boot 4000 --only "r7,baseline_cs8,baseline,p0_v2_20_cs8b" \
  --json "$A/results/arm_verdicts_r7.json" 2>&1 \
  | tee -a "$LOG" | grep -E "$ARM|baseline_cs8|SIGNED|within noise|floor|signed-but-below" || true
say "done -- write it up in RUNBOOK section 78, then register the numbers in"
say "      audit_summary_claims.py and re-run the gate (must stay exit 0 / all PASS)"
