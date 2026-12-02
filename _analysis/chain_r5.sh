#!/usr/bin/env bash
# chain_r5.sh - wait for the rounds already in flight, then spend the remaining budget
# on the three arms that the quality map says are worth buying, each on the six tasks
# where its own mechanism is densest (query files from _analysis/select_tasks.py):
#
#   r5  6 tasks  compliance mass  (note-seeded assertion worklist, §7m / PLAYBOOK §6f)
#   r3  6 tasks  retrieval  mass  (name-complete querying, §6d)
#   pf  6 tasks  analysis   mass  (documented-public-value fallback, §6c)
#
# Every stage is guarded: if the shared key cannot pay for it, the stage is skipped and
# the chain moves on.  Nothing here is pre-committed beyond the first stage, and each
# stage is a separate arm, so a skip costs information, not correctness.
#
# NOTE: do not edit a running chain script - bash reads it by byte offset.
set -uo pipefail
B=<HOST_WORKSPACE>
PY=$B/ms-agent/venv/bin/python
LOG=$B/_pilot/chain_r5.log
KEY=$B/ms-agent-r2/.tavily_key                 # K2: the key every arm below uses
QDIR=$B/_pilot

say() { echo "[chain_r5 $(date +%H:%M:%S)] $*" >> "$LOG"; }

remaining() {
  curl -s -H "Authorization: Bearer $(cat "$KEY")" \
    https://tavily.sharyuke.com/api/proxy/usage \
  | $PY -c 'import sys,json;print(json.load(sys.stdin).get("data",{}).get("remaining",-1))'
}

wait_for() {                                   # wait_for <pgrep pattern>
  while pgrep -f "$1" > /dev/null; do sleep 60; done
}

run_stage() {                                  # run_stage <arm> <limit> <workers> <query> <min>
  local arm=$1 limit=$2 workers=$3 q=$4 min=$5 r
  r=$(remaining)
  say "stage $arm: remaining=$r need>=$min query=$(basename "$q")"
  if [ "$r" -lt "$min" ]; then
    say "ABORT $arm: insufficient budget ($r < $min)"
    return 0
  fi
  QUERY_FILE=$q bash "$B/_analysis/launch_round.sh" "$arm" "$limit" "$workers" >> "$LOG" 2>&1
  sleep 30
  say "$arm launched; waiting for it to exit"
  wait_for "model_name ms_deepresearch_v2_${arm}\b"
  say "$arm finished; remaining=$(remaining)"
}

say "pid $$ started; waiting for the rounds already in flight"
wait_for 'dr_bench_runner.py'
say "no runners left; remaining=$(remaining)"

run_stage r5 6 3 "$QDIR/query_compliance6.jsonl" 950
run_stage r3 6 3 "$QDIR/query_retrieval6.jsonl"  950
run_stage pf 6 3 "$QDIR/query_analysis6.jsonl"   950

say "chain complete; remaining=$(remaining)"
