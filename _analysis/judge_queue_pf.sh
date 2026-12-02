#!/usr/bin/env bash
# Re-judge the pf arm as soon as the running judge has released the slot.
#
# Why this exists:
#   result_ms_deepresearch_v2_pf.jsonl holds 6 rows and ALL 6 are
#   "batch 1 failed after 10 retries" -- the same endpoint concurrency failure
#   that destroyed 125 of the 132 cs8 rows.  score_postfix.sh then reported rc=1.
#
# Rules this script encodes:
#   * one judge at a time (RUNBOOK 13a: two concurrent run_evaluation.py were
#     observed to stall together on a single hung HTTP request) -> wait first.
#   * --out_jsonl is append-only with no dedup, AND judge_resume.sh decides
#     "already judged" purely by whether an idx appears in the file -- it does
#     NOT skip error rows.  So the all-error file must be moved aside and a
#     fresh empty file started, or every idx looks done.
#   * judge_resume.sh derives its todo list from "$SRC"/idx-*.md.  The pf report
#     dir only holds 5 of the arm's 6 tasks (idx-42 never produced a report),
#     so 5 idx is the largest scorable set for this arm.  Record that: the
#     matched pf-vs-base6a comparison must then run on the shared 5.
#   * workers=1: the endpoint fails batch 1 whenever several requests overlap.
set -uo pipefail

WS=<HOST_WORKSPACE>
BT="$WS/DeepResearch Bench II/DeepResearch-Bench-II"
SRC="$BT/report_census_pf/ms_deepresearch_v2_pf"
OUT=result_ms_deepresearch_v2_pf.jsonl

echo "[queue_pf $(date +%H:%M:%S)] waiting for the running judge to exit"
while pgrep -f 'run_evaluation[.]py' > /dev/null 2>&1; do sleep 30; done
echo "[queue_pf $(date +%H:%M:%S)] judge slot free; $(ls "$SRC"/idx-*.md 2>/dev/null | wc -l) idx available in $SRC"

if [ -s "$BT/$OUT" ]; then
  n_err=$(grep -c '"error"' "$BT/$OUT" 2>/dev/null || true)
  mv "$BT/$OUT" "$BT/${OUT%.jsonl}.allerr-$(date +%H%M%S).jsonl"
  echo "[queue_pf] archived the old $OUT ($n_err rows containing \"error\")"
fi
: > "$BT/$OUT"

exec bash "$WS/_analysis/judge_resume.sh" "$SRC" "$OUT" 3 1
