#!/usr/bin/env bash
# Score one ms-agent arm on DeepResearch Bench II.
#
#   score_arm.sh <arm_name>
#
# Expects the raw runner output at
#   <ws>/ms-agent/ms-agent/eval/dr_bench/results/raw_data/<arm_name>.jsonl
# and writes, inside the bench repo:
#   report_<arm_name>/<arm_name>/idx-<N>.md   (judge input)
#   result_<arm_name>.jsonl                   (judge output, appended)
#   agg_<arm_name>*.csv                       (aggregated scores)
#
# Notes:
#   * run_evaluation.py iterates the FIRST-LEVEL subdirectories of --pdf_dir and
#     uses each subdirectory name as the model name, so --pdf_dir must contain
#     only the arm being scored (hence the dedicated report_<arm_name>/ dir).
#   * --out_jsonl is opened in append mode with no dedup: always use a fresh
#     file name, and delete it before re-scoring the same arm.
#   * chunk_size 8 reproduces the clean baseline judging batch size
#     (the bench .env has CHUNK_SIZE=25, which is NOT comparable).
#   * max_workers 1, NOT 5.  Measured 2026-11-25: with --max_workers 5 the judge
#     endpoint failed the FIRST request of every batch (125 of 132 rows came back
#     as {"result":{"error":"batch 1 failed after 10 retries"}}), while /models
#     answered 200 in 19 ms and a single completion succeeded.  Throughput is not
#     worth a silently empty arm (RUNBOOK §56).
set -euo pipefail

ARM="${1:?usage: score_arm.sh <arm_name>}"
WS=<HOST_WORKSPACE>
BENCH="$WS/DeepResearch Bench II/DeepResearch-Bench-II"
PY="$WS/ms-agent/venv/bin/python"
RAW="$WS/ms-agent/ms-agent/eval/dr_bench/results/raw_data/${ARM}.jsonl"

[ -f "$RAW" ] || { echo "missing raw jsonl: $RAW" >&2; exit 1; }

cd "$BENCH"
mkdir -p "report_${ARM}/${ARM}"

echo "[1/3] convert raw -> report_${ARM}/${ARM}/idx-*.md"
"$PY" convert_dr_output.py \
  --input "$RAW" \
  --tasks tasks_and_rubrics.jsonl \
  --output_dir "report_${ARM}/${ARM}"

echo "[2/3] judge (chunk_size=8, max_workers=1) -> result_${ARM}.jsonl"
"$PY" run_evaluation.py \
  --pdf_dir "report_${ARM}" \
  --out_jsonl "result_${ARM}.jsonl" \
  --tasks_jsonl tasks_and_rubrics.jsonl \
  --chunk_size 8 \
  --max_workers 1 \
  --log_file "run_eval_${ARM}.log"

echo "[3/3] aggregate -> agg_${ARM}*.csv"
"$PY" aggregate_scores.py \
  --input "result_${ARM}.jsonl" \
  --output-prefix "agg_${ARM}" \
  --tasks-file "tasks_and_rubrics.jsonl"

echo "done."
echo "  reports : report_${ARM}/${ARM}/"
echo "  results : result_${ARM}.jsonl"
echo "  summary : agg_${ARM}*.csv"
echo
echo "compare with the baseline:"
echo "  $PY $WS/_analysis/pair_result.py \\"
echo "    \"$BENCH/result_ms_deepresearch_v2_baseline.jsonl\" \\"
echo "    \"$BENCH/result_${ARM}.jsonl\""
