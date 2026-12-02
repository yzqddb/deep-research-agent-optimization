#!/usr/bin/env bash
# finish_idx2.sh -- wait for the chunk_size-2 re-judge of idx 2 to finish, fold it into the
# R1-pre result, and re-run the R1-pre verdict with the complete matched 15-idx set.
#
# Background: the arm-level judge wrote 15 rows for r1pre, one of which is an error
# (idx=2, "batch 8 failed after 10 retries" -- run_evaluation.py's batch validator cannot
# handle a 109-criteria rubric against a 93 kB report at --chunk_size 8, see RUNBOOK 18).
# The recheck is judged from a one-file subset dir at --chunk_size 2. Until it lands, every
# R1-pre comparison is over 14 idx, not 15.
#
# Unattended: safe to run in the background. Logs to _analysis/idx2_finish.log.
set -uo pipefail
B=<HOST_WORKSPACE>
BT="$B/DeepResearch Bench II/DeepResearch-Bench-II"
PY=$B/ms-agent/venv/bin/python
LOG=$B/_analysis/idx2_finish.log

say() { echo "[$(date +%H:%M:%S)] $*"; }

say "waiting for the idx-2 recheck judge to exit"
while pgrep -f 'run_evaluation[.]py' > /dev/null; do sleep 20; done
say "no run_evaluation.py running any more"

RECHECK=$BT/result_subset_idx2_cs2.jsonl
if [ ! -s "$RECHECK" ]; then
  say "ABORT: $RECHECK was never written -- idx 2 stays unjudged; R1-pre remains a 14-idx read"
  exit 2
fi

# Refuse to fold in another failure: the point of the rerun was to replace the error row.
if "$PY" - "$RECHECK" <<'EOF'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
bad = [r.get("idx") for r in rows if isinstance(r.get("result"), dict) and r["result"].get("error")]
print(f"  recheck rows={len(rows)} errors={bad}")
raise SystemExit(1 if bad or not rows else 0)
EOF
then say "recheck looks clean"; else say "ABORT: recheck still contains an error row"; exit 3; fi

FULL=$BT/result_ms_deepresearch_v2_r1_full.jsonl
say "merging arm result + recheck -> $(basename "$FULL")"
"$PY" $B/_analysis/merge_results.py \
  --in "$BT/result_ms_deepresearch_v2_r1.jsonl" \
  --in "$RECHECK" \
  --out "$FULL" --drop-errors || { say "merge failed"; exit 4; }

cd "$BT" || exit 5
say "=== R1-pre verdict over the complete matched set (15 idx) ==="
"$PY" $B/_analysis/pair_result.py "$BT/result_ms_deepresearch_v2_baseline.jsonl" "$FULL" 2>&1 | tail -40
say "=== per-task paired view (more reliable than pooled item counts) ==="
"$PY" $B/_analysis/four_point.py \
  baseline="$BT/result_ms_deepresearch_v2_baseline.jsonl" \
  r1pre_full="$FULL" --first baseline 2>&1 | tail -30
say "=== which tasks moved the analysis delta ==="
"$PY" $B/_analysis/dim_shift.py "$BT/result_ms_deepresearch_v2_baseline.jsonl" "$FULL" 2>&1 | tail -30
say "done"
