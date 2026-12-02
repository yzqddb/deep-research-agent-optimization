#!/usr/bin/env bash
# Protocol-matched full-set anchor
# ---------------------------------------------------------------------------------------------
# The shipped full-set numbers are NOT protocol-matched:
#   * `baseline`      was judged with the bench default  chunk_size 25   -> macro 0.4223
#   * `p0_v2_20`      was judged with the bench default  chunk_size 25   -> macro 0.4170
#   * `p0_v2_20_cs8b` is being judged with            chunk_size 8
# So the claim "the judging protocol is part of the number" currently rests on a partial file
# (n=43/132 of one arm).  Judging costs NO Tavily credits -- it only costs machine time -- so the
# cheap way to close it is to re-judge the SAME 132 baseline report files under chunk_size 8 and
# then ask two questions:
#   1. baseline_cs8 vs baseline      -> how much does the protocol alone move the anchor?
#   2. p0_v2_20_cs8b vs baseline_cs8 -> does the arm delta survive a protocol-matched comparison?
#
# Every judgment goes through _analysis/judge_resume.sh (slice-wise, append-only): a bare
# run_evaluation.py writes its output only at the very end, so an interrupted run loses everything.
# The judge endpoint is globally serialised (single endpoint, --max_workers 1): wait_lock() first.
#
# Usage: setsid nohup bash _analysis/judge_baseline_cs8.sh >> _pilot/judge_baseline_cs8.log 2>&1 &
set -u

B=$(cd "$(dirname "$0")/.." && pwd)
PY="$B/ms-agent/venv/bin/python"
LOG="$B/_pilot/judge_baseline_cs8.log"
SLICE=${SLICE:-6}
WORKERS=${WORKERS:-1}

# Discover the bench repo instead of trusting a typed path: a hand-typed space can carry a
# different code point than the on-disk name, and then isdir() is False while `ls` still lists it.
BT=$("$PY" -c "import os;B='$B';print([os.path.join(B,n,c) for n in os.listdir(B) if os.path.isdir(os.path.join(B,n)) and 'Bench' in n for c in os.listdir(os.path.join(B,n)) if c.startswith('DeepResearch-Bench-II')][0])")

say() { echo "[bcs8 $(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

ok_rows() {  # count SUCCESSFUL rows; an error row is not a judgement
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
    say "a judge is running; waiting for the global judge lock"
    sleep 120
  done
}

# Priority gate.  This job is a 132-idx protocol anchor, i.e. hours of endpoint time, and all
# three drivers poll for the same global lock, so without an explicit gate it can win the race
# against the small arms whose judged rows are what the deliverables are actually waiting on
# (does the extractor change hold up on a second subset? is the honesty-rule repair neutral or
# negative?).  Print what is missing and yield.
small_arms_done() {          # 0 = every small arm is judged; 1 = print "<arm>:<have>/<need>"
  local arm src need have
  for arm in pf base6c base6a r6 r6a; do
    src="$BT/report_ms_deepresearch_v2_${arm}/ms_deepresearch_v2_${arm}"
    [ -d "$src" ] || continue
    need=$(ls "$src"/idx-*.md 2>/dev/null | wc -l | tr -d ' ')
    [ "${need:-0}" -ge 1 ] || continue
    have=$(ok_rows "$BT/result_ms_deepresearch_v2_${arm}.jsonl")
    if [ "$have" -lt "$need" ]; then echo "$arm:$have/$need"; return 1; fi
  done
  return 0
}

cs8b_pending() {             # 0 = the other full-set run still has rows left, 1 = it is done
  local src need have
  src="$BT/report_p0_cs8/ms_deepresearch_v2_p0_v2_20"
  [ -d "$src" ] || return 1
  need=$(ls "$src"/idx-*.md 2>/dev/null | wc -l | tr -d ' ')
  have=$(ok_rows "$BT/result_ms_deepresearch_v2_p0_v2_20_cs8b.jsonl")
  [ "${have:-0}" -lt "${need:-1}" ]
}

cd "$BT" || exit 1
SRC="$BT/report_baseline/ms_deepresearch_v2_baseline"
OUT="result_ms_deepresearch_v2_baseline_cs8.jsonl"

if [ ! -d "$SRC" ]; then
  say "FATAL: no report dir at $SRC"
  exit 1
fi
need=$(ls "$SRC"/idx-*.md 2>/dev/null | wc -l | tr -d ' ')
if [ "${need:-0}" -lt 1 ]; then
  say "FATAL: no idx-*.md under $SRC"
  exit 1
fi

say "start: $need baseline report(s), slice=$SLICE workers=$WORKERS, out=$OUT"

# Yield to the decision-relevant jobs first (bounded so the anchor cannot be starved forever:
# 60 x 300 s = 5 h, after which it proceeds and says so).
for _ in $(seq 1 60); do
  if ! pending=$(small_arms_done); then
    say "priority gate: small arms not judged yet ($pending) - yielding"
    sleep 300
    continue
  fi
  if cs8b_pending; then
    say "priority gate: p0_v2_20_cs8b (the other full-set run) is not done - yielding"
    sleep 300
    continue
  fi
  break
done
if ! small_arms_done > /dev/null; then
  say "priority gate expired after ~5 h with small arms still unjudged - proceeding anyway"
fi
wait_lock

have=$(ok_rows "$OUT")
if [ "$have" -ge "$need" ]; then
  say "already holds $have/$need usable rows - nothing to judge"
else
  say "judging $need idx under chunk_size 8 (usable so far: $have)"
  bash "$B/_analysis/judge_resume.sh" "$SRC" "$OUT" "$SLICE" "$WORKERS" >> "$LOG" 2>&1
  say "after judging: $(ok_rows "$OUT")/$need usable rows"
fi

say "protocol verdicts (separate json so the authoritative arm_verdicts.json is untouched):"
"$PY" "$B/_analysis/arm_verdicts.py" --only "baseline_cs8,baseline,p0_v2_20_cs8b,p0_v2_20" \
  --json "$B/_analysis/results/arm_verdicts_protocol.json" 2>&1 | tail -40 | tee -a "$LOG"
say "done"
