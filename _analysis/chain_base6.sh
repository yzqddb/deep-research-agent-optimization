#!/usr/bin/env bash
# chain_base6.sh - run the SECOND matched-reference round (base6a, the subset the pf arm
# used) only after base6c (the subset r5/r6 used) has finished, and only if the Tavily
# pool can afford it.
#
# Why these arms exist: the truncation fix (_BUNDLE_CHAR_BUDGET + SELF_MANAGED_OUTPUT in
# projects/deep_research/v2/tools/report_tool.py) landed in every tree on 11-19 16:40,
# while the baseline arm itself ran 11-18 11:04-11:37.  So every arm's delta vs baseline
# is (intervention + truncation fix) and the fix has never been priced.  base6c/base6a
# re-run the baseline PROMPTS plus exactly those later non-prompt patches -- that tree is
# ms-agent-bf, NOT ms-agent/ms-agent (which has been the R1 tree since 11-19 13:27), on
# the same task subsets, so r5/r6 vs base6c and pf vs base6a cancel the patches while
# (base6 - baseline) prices them.
#
# One key, one round at a time: both base6 arms run from ms-agent-bf and therefore use
# ms-agent-bf/.tavily_key (thb-34vfn7sdx..., the same K2 that r2/r5/r6/pf use), so the
# second round must not start until the first runner is gone.
set -uo pipefail
B=<HOST_WORKSPACE>
A=$B/_analysis
PY=$B/ms-agent/venv/bin/python
KEYFILE=$B/ms-agent-bf/.tavily_key        # base6c/base6a both run from ms-agent-bf
RAW_C=$B/ms-agent/ms-agent/eval/dr_bench/results/raw_data/ms_deepresearch_v2_base6c.jsonl
LOG=$B/_pilot/chain_base6.log

say() { echo "[chain_base6 $(date +%H:%M:%S)] $*" >> "$LOG"; }
remaining() {
  # NOTE: the usage endpoint is PER KEY FILE.  Querying the wrong tree's key reports a
  # different pool, so the key used here must be the key the round will actually spend.
  curl -s -H "Authorization: Bearer $(cat "$KEYFILE")" \
    "https://tavily.sharyuke.com/api/proxy/usage" \
    | "$PY" -c 'import sys,json;print(json.load(sys.stdin)["data"]["remaining"])' 2>/dev/null || echo 0
}

count_rows() {
  # python, not `wc -l`: wc undercounts by one whenever the file's last line has no
  # trailing newline, which is exactly the state a runner leaves behind mid-write.
  "$PY" -c 'import sys
try:
    print(sum(1 for _ in open(sys.argv[1], encoding="utf-8")))
except FileNotFoundError:
    print(0)' "$1" 2>/dev/null || echo 0
}

say "chain start; waiting for the base6c runner to exit"
# Two conditions, in this order, because `pgrep -f "<model_name string>"` also matches
# the operator's own `bash -lc` diagnostic command line (self-match trap): rows first,
# then "is any runner still alive at all".
while :; do
  rows_now=$(count_rows "$RAW_C")
  [ "$rows_now" -ge 6 ] && break
  pgrep -f 'dr_bench_runner[.]py' > /dev/null 2>&1 || break
  sleep 120
done

rows=$(count_rows "$RAW_C")
say "base6c runner exited; raw rows=$rows"
if [ "$rows" -lt 6 ]; then
  say "STAGE-FAILED base6c produced $rows/6 rows -- refusing to start base6a (exit code is not evidence)"
  exit 1
fi

rem=$(remaining); say "balance remaining=$rem (key $(cut -c1-13 "$KEYFILE"))"
if [ "$rem" -lt 1200 ]; then
  say "ABORT: remaining=$rem < 1200 needed for base6a (6 tasks, measured ~142 credits/task)"
  exit 1
fi

QUERY_FILE=$B/_pilot/query_analysis6.jsonl bash "$A/launch_round.sh" base6a 6 3 >> "$LOG" 2>&1
sleep 5
pgrep -af "model_name ms_deepresearch_v2_base6a" >> "$LOG" 2>&1
say "base6a launched (see $LOG)"
