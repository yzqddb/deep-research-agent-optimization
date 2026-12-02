#!/usr/bin/env bash
# Chain: finish the one missing small-arm judgement, then run the 132-idx protocol anchor.
#
# Why this exists: judge_baseline_cs8.sh has a priority gate that (a) waits for the small arms
# and (b) waits for p0_v2_20_cs8b to be complete.  cs8b is missing exactly one idx (105, whose
# only row is the error "batch 7 failed after 10 retries"), and the gate counts that as pending,
# so starting the anchor bare would stall a multi-hour job behind the 5 h gate timeout.
# Re-judge that single idx first (judging costs no Tavily credits), then hand off.
#
# Usage: setsid nohup bash _analysis/chain_cs8_anchor.sh >> _pilot/chain_cs8_anchor.log 2>&1 &
set -u

B=<HOST_WORKSPACE>
BT="$B/DeepResearch Bench II/DeepResearch-Bench-II"
PY="$B/ms-agent/venv/bin/python"
LOG="$B/_pilot/chain_cs8_anchor.log"

say() { echo "[chain $(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

ok_rows() {  # an error row is not a judgement
  "$PY" -c '
import json, sys
ok = 0
try:
    for line in open(sys.argv[1], encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        if isinstance(d.get("result"), dict) and d["result"].get("error"):
            continue
        ok += 1
except FileNotFoundError:
    pass
print(ok)' "$1"
}

wait_lock() {
  while pgrep -f 'run_evaluation[.]py' > /dev/null 2>&1; do
    say "waiting for the global judge lock"
    sleep 60
  done
}

CS8B="$BT/result_ms_deepresearch_v2_p0_v2_20_cs8b.jsonl"

say "start: waiting for the r6a judge to release the endpoint"
wait_lock

say "step A: re-judge the missing cs8b idx (usable now $(ok_rows "$CS8B")/132)"
bash "$B/_analysis/judge_resume.sh" "$BT/report_p0_cs8/ms_deepresearch_v2_p0_v2_20" \
     result_ms_deepresearch_v2_p0_v2_20_cs8b.jsonl 6 1 >> "$LOG" 2>&1
say "after step A: cs8b holds $(ok_rows "$CS8B")/132 usable rows"

wait_lock
say "step B: handing off to the 132-idx protocol anchor (priority gate should now pass)"
BLOG="$B/_pilot/judge_baseline_cs8.log"
bash "$B/_analysis/judge_baseline_cs8.sh" >> "$BLOG" 2>&1
say "step B returned: baseline_cs8 holds $(ok_rows "$BT/result_ms_deepresearch_v2_baseline_cs8.jsonl")/132 usable rows"
say "chain done"
