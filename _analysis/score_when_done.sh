#!/usr/bin/env bash
# score_when_done.sh -- unattended: wait for the r1b and r2b runners to exit, then judge them
# and print the matched-subset comparison. Judge scoring is free (no Tavily credits) but slow,
# so it must never be run in the foreground and never concurrently with another judge.
#
# Why the watcher exists: the r1b round is not covered by chain_pf_r3_bf.sh (that chain waits on
# the r2b runner, which shares the same results tree). Without this, the r1b arm would sit
# unscored until someone remembered it.
set -uo pipefail
B=<HOST_WORKSPACE>
LOG=$B/_analysis/score_when_done.log
exec >> "$LOG" 2>&1
say() { printf '[score-watch %s] %s\n' "$(date +%H:%M:%S)" "$*"; }

alive() {   # $1 = runner cwd
  local p
  for p in $(pgrep -f 'dr_bench_runner[.]py' 2>/dev/null); do
    [ "$(readlink /proc/$p/cwd 2>/dev/null)" = "$1" ] && return 0
  done
  return 1
}

say "watching r1b (cwd $B/ms-agent/ms-agent) and r2b (cwd $B/ms-agent-r2)"
while alive "$B/ms-agent/ms-agent" || alive "$B/ms-agent-r2"; do sleep 60; done
say "both runners exited"

RES=$B/ms-agent/ms-agent/eval/dr_bench/results
for a in r1b r2b; do
  d=$RES/runs_$a/ms_deepresearch_v2_$a
  say "$a: dirs=$(ls -d $d/*/ 2>/dev/null | wc -l) reports=$(ls $d/*/final_report.md 2>/dev/null | wc -l)"
done

say "starting score_postfix.sh (r1b, r2b)"
OPENAI_TIMEOUT=300 PYTHONUNBUFFERED=1 bash "$B/_analysis/score_postfix.sh" \
  ms_deepresearch_v2_r1b ms_deepresearch_v2_r2b
say "score_postfix.sh exited rc=$?"
say "done"
