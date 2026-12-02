#!/usr/bin/env bash
# criterion_after_judge.sh -- when the r1b / r2b judge runs finish, run the criterion-level
# instrument on each and the matched comparison against baseline. Zero credits, purely local.
#
# Waits for: no run_evaluation.py alive, and both result files present with a plausible row count.
# Appends to _analysis/criterion_after_judge.log.
set -uo pipefail
B=<HOST_WORKSPACE>
PY=$B/ms-agent/venv/bin/python
RES=$B/ms-agent/ms-agent/eval/dr_bench/results
BENCH="$B/DeepResearch Bench II/DeepResearch-Bench-II"
LOG=$B/_analysis/criterion_after_judge.log
exec >> "$LOG" 2>&1
say() { printf '[criterion-watch %s] %s\n' "$(date +%H:%M:%S)" "$*"; }

say "armed; waiting for r1b and r2b judge runs"
while :; do
  busy=$(pgrep -f 'run_evaluation[.]py' | wc -l)
  n1=$(grep -c '' "$BENCH/result_ms_deepresearch_v2_r1b.jsonl" 2>/dev/null || echo 0)
  n2=$(grep -c '' "$BENCH/result_ms_deepresearch_v2_r2b.jsonl" 2>/dev/null || echo 0)
  if [ "$busy" -eq 0 ] && [ "${n1:-0}" -ge 6 ] && [ "${n2:-0}" -ge 6 ]; then
    break
  fi
  sleep 60
done
say "judge runs finished (r1b=$n1 rows, r2b=$n2 rows)"

for arm in r1b r2b; do
  res=$BENCH/result_ms_deepresearch_v2_$arm.jsonl
  [ -s "$res" ] || { say "$arm: no result file, skipping"; continue; }
  say "$arm: criterion_layer_score.py"
  "$PY" "$B/_analysis/criterion_layer_score.py" \
      --runs "$RES/runs_$arm/ms_deepresearch_v2_$arm" --result "$res" \
      --label "$arm" --workers 6 \
      --json "$B/_analysis/results/criterion_layer_$arm.json" || say "$arm: instrument failed rc=$?"
done

args=()
for arm in baseline r1b r2b r1pre; do
  f=$B/_analysis/results/criterion_layer_$arm.json
  [ -s "$f" ] && args+=(--arm "$arm=$f")
done
if [ ${#args[@]} -ge 2 ]; then
  say "matched comparison: ${args[*]}"
  "$PY" "$B/_analysis/criterion_match.py" "${args[@]}" \
      --json "$B/_analysis/results/criterion_match_judged.json" || say "match failed rc=$?"
fi
say "done at $(date +%H:%M:%S)"
