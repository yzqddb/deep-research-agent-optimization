#!/usr/bin/env bash
# Endgame driver for the four small arms (pf / base6c / base6a / r6):
#   1. wait until no judge is running (the judge lock is global),
#   2. judge every arm whose report set is complete but whose judged file is not,
#   3. print the consolidated verdict table.
#
# Every judgment goes through _analysis/judge_resume.sh (slice-wise, append-only).
# A bare `run_evaluation.py` writes its output only once, at the very end, so an
# interrupted run loses *everything* -- we have already paid for that lesson twice
# (the 125-error cs8 file, and the pf re-judge that vanished without a trace).
#
# Usage: setsid nohup bash _analysis/final_arms.sh >> _pilot/final_arms.log 2>&1 &
set -u

B=$(cd "$(dirname "$0")/.." && pwd)
PY="$B/ms-agent/venv/bin/python"
LOG="$B/_pilot/final_arms.log"
SLICE=${SLICE:-3}
WORKERS=${WORKERS:-1}

# Discover the bench repo instead of trusting a typed path: a hand-typed space
# can carry a different code point than the on-disk name, and then isdir() is
# False while `ls` cheerfully lists the directory.
BT=$("$PY" -c "import os;B='$B';print([os.path.join(B,n,c) for n in os.listdir(B) if os.path.isdir(os.path.join(B,n)) and 'Bench' in n for c in os.listdir(os.path.join(B,n)) if c.startswith('DeepResearch-Bench-II')][0])")

say() { echo "[final $(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

ok_rows() {
  "$PY" -c '
import json, sys
p = sys.argv[1]
ok = 0
try:
    for line in open(p, encoding="utf-8"):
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
    sleep 60
  done
}

cd "$BT" || exit 1
say "start (slice=$SLICE workers=$WORKERS) repo=$BT"

for arm in pf base6c base6a r6; do
  src="$BT/report_ms_deepresearch_v2_${arm}/ms_deepresearch_v2_${arm}"
  out="result_ms_deepresearch_v2_${arm}.jsonl"
  if [ ! -d "$src" ]; then
    say "$arm: no report dir yet - skipped"
    continue
  fi
  need=$(ls "$src"/idx-*.md 2>/dev/null | wc -l | tr -d ' ')
  if [ "${need:-0}" -eq 0 ]; then
    say "$arm: report dir is empty - skipped"
    continue
  fi
  have=$(ok_rows "$out")
  if [ "$have" -ge "$need" ]; then
    say "$arm: already holds $have/$need usable rows - nothing to do"
    continue
  fi
  wait_lock
  say "$arm: judging $need idx (usable so far: $have)"
  bash "$B/_analysis/judge_resume.sh" "$src" "$out" "$SLICE" "$WORKERS" >> "$LOG" 2>&1
  say "$arm: now $(ok_rows "$out")/$need usable rows"
done

say "verdicts:"
"$PY" "$B/_analysis/arm_verdicts.py" --json "$B/_analysis/results/arm_verdicts.json" 2>&1 | tail -40 | tee -a "$LOG"
say "done"
