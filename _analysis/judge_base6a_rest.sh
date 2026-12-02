#!/usr/bin/env bash
# Judge the one base6a idx that was never judged (idx 42 was missing because the report
# conversion for the small arms had never been run; see RUNBOOK 'base6a stuck at 5/6').
#
# Why this file exists: `_analysis/score_watch_v3.sh` judged the small arms and then stopped
# itself ("all arms judged; stopping"), so nothing is left to judge base6a.  `_analysis/
# judge_baseline_cs8.sh` has a priority gate that refuses to start the 132-idx protocol anchor
# while any small arm is short of judged rows, and it prints
#     base6a:5/6 ... - yielding
# every 5 min for up to ~5 h.  So base6a's last idx is the single row standing between us and
# the full-set protocol-matched anchor (baseline_cs8) plus the r6a vs base6a verdict.
#
# The judge endpoint is globally serialised (single endpoint, --max_workers 1): wait for
# `run_evaluation.py` to be gone first, exactly like the other drivers do.
#
# Usage: setsid nohup bash _analysis/judge_base6a_rest.sh >/dev/null 2>&1 &
set -u

B=$(cd "$(dirname "$0")/.." && pwd)
PY="$B/ms-agent/venv/bin/python"
LOG="$B/_pilot/judge_base6a_rest.log"

# Discover the bench repo instead of trusting a typed path (a hand-typed space can carry a
# different code point, and then isdir() is False while `ls` still lists it).
BT=$("$PY" -c "import os;B='$B';print([os.path.join(B,n,c) for n in os.listdir(B) if os.path.isdir(os.path.join(B,n)) and 'Bench' in n for c in os.listdir(os.path.join(B,n)) if c.startswith('DeepResearch-Bench-II')][0])")

say() { echo "[b6a $(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

ok_rows() {   # count SUCCESSFUL rows; an error row is not a judgement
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

SRC="$BT/report_ms_deepresearch_v2_base6a/ms_deepresearch_v2_base6a"
OUT="$BT/result_ms_deepresearch_v2_base6a.jsonl"
NEED=$(ls "$SRC"/idx-*.md 2>/dev/null | wc -l | tr -d ' ')
HAVE=$(ok_rows "$OUT")
say "start: src has ${NEED:-0} idx, already ${HAVE} usable row(s)"

if [ "${NEED:-0}" -lt 1 ]; then say "FATAL: no idx-*.md under $SRC"; exit 1; fi
if [ "$HAVE" -ge "$NEED" ]; then say "nothing to judge (${HAVE}/${NEED})"; exit 0; fi

while pgrep -f 'run_evaluation[.]py' > /dev/null 2>&1; do
  say "a judge is running; waiting for the global judge lock"
  sleep 120
done

cd "$BT" || exit 1
say "judging up to ${NEED} idx under chunk_size 8 (usable so far: ${HAVE})"
bash "$B/_analysis/judge_resume.sh" "$SRC" "$OUT" 6 1 >> "$LOG" 2>&1
say "judge_resume returned; usable rows now $(ok_rows "$OUT")/${NEED}"
