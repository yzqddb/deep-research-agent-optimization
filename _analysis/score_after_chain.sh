#!/usr/bin/env bash
# score_after_chain.sh -- unattended: wait for the pf -> r3 -> bf chain to finish, then judge
# whichever of those arms produced a raw run file but has not been scored yet.
#
# Companion to score_when_done.sh, which covers r1b/r2b. Kept separate on purpose: two judges must
# never run at once (score_postfix.sh aborts if run_evaluation.py is already alive), and the two
# watchers wait on different conditions. Output appends to _analysis/score_after_chain.log.
set -uo pipefail
B=<HOST_WORKSPACE>
LOG=$B/_analysis/score_after_chain.log
CHAIN_PID=$(pgrep -f 'chain_pf_r3_bf[.]sh' | head -1)
exec >> "$LOG" 2>&1
say() { printf '[after-chain %s] %s\n' "$(date +%H:%M:%S)" "$*"; }

say "waiting for chain_pf_r3_bf.sh (pid ${CHAIN_PID:-none}) to exit"
while pgrep -f 'chain_pf_r3_bf[.]sh' >/dev/null 2>&1; do sleep 60; done
# the chain hands off to launch_round.sh -> dr_bench_runner.py; wait for that too
while pgrep -f 'dr_bench_runner[.]py' >/dev/null 2>&1; do sleep 60; done
say "chain and all runners are gone"

RES=$B/ms-agent/ms-agent/eval/dr_bench/results
BENCH="$B/DeepResearch Bench II/DeepResearch-Bench-II"
PENDING=()
for a in pf r3 bf; do
  model=ms_deepresearch_v2_$a
  raw=$RES/raw_data/$model.jsonl
  if [ -s "$raw" ] && [ ! -s "$BENCH/result_$model.jsonl" ]; then
    PENDING+=("$model")
    say "$a: raw=$(wc -l < "$raw") rows -> will score"
  else
    say "$a: nothing to do (raw=$([ -s "$raw" ] && wc -l < "$raw" || echo 0) rows, result=$([ -s "$BENCH/result_$model.jsonl" ] && echo present || echo absent))"
  fi
done

if [ ${#PENDING[@]} -gt 0 ]; then
  for attempt in 1 2 3 4 5 6; do
    say "attempt $attempt: score_postfix.sh ${PENDING[*]}"
    OPENAI_TIMEOUT=300 PYTHONUNBUFFERED=1 bash "$B/_analysis/score_postfix.sh" "${PENDING[@]}"
    rc=$?
    say "score_postfix.sh rc=$rc"
    # rc=2 means another judge was alive; back off and retry. Anything else is final.
    [ "$rc" -ne 2 ] && break
    sleep 300
  done
fi
say "done at $(date +%H:%M:%S)"
