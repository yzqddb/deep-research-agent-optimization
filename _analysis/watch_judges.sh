#!/usr/bin/env bash
# Detached milestone watcher for the two remaining judging debts.
#
# The DSH background-job wrapper kills a command at its 10-minute cap, so this runs under
# setsid and only writes to a log; poll the log (or the DONE marker) instead of blocking.
#
# Milestones logged here:
#   A. r6a reaches 6 usable rows        -> regenerate arm_verdicts.json (--boot 4000) and log r6a pairs
#   B. cs8b reaches 132 usable rows     -> log the one-idx repair result
#   C. baseline_cs8 reaches 132 rows    -> regenerate the protocol artifact and log the two protocol answers
set -u

B=<HOST_WORKSPACE>
BT="$B/DeepResearch Bench II/DeepResearch-Bench-II"
PY="$B/ms-agent/venv/bin/python"
LOG="$B/_pilot/watch_judges.log"
DONE="$B/_pilot/watch_judges.DONE"

say() { echo "[watch $(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

count_ok() {
  "$PY" -c '
import json, sys
n = 0
try:
    for line in open(sys.argv[1], encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        if isinstance(o.get("result"), dict) and o["result"].get("error"):
            continue
        n += 1
except FileNotFoundError:
    pass
print(n)' "$1"
}

wait_for() {  # wait_for <jsonl> <target> <label>
  local f="$1" target="$2" label="$3" n
  while :; do
    n=$(count_ok "$f")
    if [ "$n" -ge "$target" ]; then say "$label: $n usable rows (target $target)"; return 0; fi
    sleep 60
  done
}

rm -f "$DONE"
say "watcher start"

R6A="$BT/result_ms_deepresearch_v2_r6a.jsonl"
wait_for "$R6A" 6 "r6a"
say "milestone A: regenerating arm_verdicts.json at --boot 4000"
"$PY" "$B/_analysis/arm_verdicts.py" --boot 4000 --json "$B/_analysis/results/arm_verdicts.json" \
  >> "$LOG" 2>&1
grep -E 'r6a|base6a' "$LOG" | tail -6

CS8B="$BT/result_ms_deepresearch_v2_p0_v2_20_cs8b.jsonl"
wait_for "$CS8B" 132 "cs8b"
say "milestone B: cs8b complete at $(count_ok "$CS8B")/132 - the anchor gate can now pass"

BCS8="$BT/result_ms_deepresearch_v2_baseline_cs8.jsonl"
wait_for "$BCS8" 132 "baseline_cs8"
say "milestone C: regenerating the protocol artifact"
"$PY" "$B/_analysis/arm_verdicts.py" --boot 4000 \
  --only "baseline_cs8,baseline,p0_v2_20_cs8b,p0_v2_20" \
  --json "$B/_analysis/results/arm_verdicts_protocol.json" >> "$LOG" 2>&1

say "ALL MILESTONES REACHED"
echo "watch_judges done at $(date -Is)" > "$DONE"
