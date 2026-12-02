#!/usr/bin/env bash
# chain_resume.sh - resume the two stages that the overnight WSL shutdown killed.
#
#   What happened: chain_r5.sh ran r5 (complete, judged 6/6) and launched r3 at
#   23:34; the host went down ~01:14, which killed the chain, the score watcher and
#   the r3 runner after 3 of 6 tasks.  WSL rebooted at 11:48 next morning.
#
#   r3 6 tasks : 3 already finished (task6+ / task16+ / task21+); the runner skips
#                ids already present in raw_data, so the same query file with the
#                same limit resumes exactly the missing three.
#   pf 6 tasks : never started.
#
# Each stage is budget-guarded on the shared key; a skip costs information, not
# correctness.
#
# NOTE: do not edit a running chain script - bash reads it by byte offset.
set -uo pipefail
B=<HOST_WORKSPACE>
PY=$B/ms-agent/venv/bin/python
RES=$B/ms-agent/ms-agent/eval/dr_bench/results  # shared results tree (all arms)
LOG=$B/_pilot/chain_resume.log
KEY=$B/ms-agent-r2/.tavily_key                 # K2: the key every arm below uses
QDIR=$B/_pilot

say() { echo "[chain_resume $(date +%H:%M:%S)] $*" >> "$LOG"; }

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
  # A runner that exits is not the same as a round that produced results: the first
  # two pf attempts both died with APIConnectionError after ~10 min and left raw=0,
  # yet the old chain printed "pf finished" and moved on.  Assert the artefact.
  local n
  n=$( [ -s "$RES/raw_data/ms_deepresearch_v2_${arm}.jsonl" ] && wc -l < "$RES/raw_data/ms_deepresearch_v2_${arm}.jsonl" | tr -d ' ' || echo 0 )
  if [ "$n" -lt "$limit" ]; then
    say "STAGE-FAILED $arm: raw=$n/$limit rows after the runner exited (exit code is not evidence)"
    return 1
  fi
  say "$arm finished; raw=$n rows; remaining=$(remaining)"
}

say "pid $$ started; waiting for runners in flight"
wait_for 'dr_bench_runner.py'
say "no runners left; remaining=$(remaining)"

run_stage r3 6 3 "$QDIR/query_retrieval6.jsonl" 450
run_stage pf 6 3 "$QDIR/query_analysis6.jsonl"  450

say "chain complete; remaining=$(remaining)"
