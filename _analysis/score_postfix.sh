#!/usr/bin/env bash
# Score the post-fix arms and print the matched-subset comparison.
#
#   score_postfix.sh [arm ...]        # default: ms_deepresearch_v2_r1b ms_deepresearch_v2_r2b
#
# Why this exists: judge scoring is free (no Tavily credits) but slow, and the
# arm files appear at different times. This walks whatever raw jsonl exists,
# skips arms already scored, then runs the four-arm comparison on the tasks the
# arms actually share.
#
# Rules carried over from score_arm.sh:
#   * --out_jsonl is append-only with no dedup -> never re-score into an existing
#     result file; delete it first if you really mean to.
#   * chunk_size is pinned to 8 inside score_arm.sh; the bench .env has 25 and is
#     not comparable with the baseline arm.
#   * Run one judge at a time. Two concurrent run_evaluation.py processes were
#     already observed to stall on a single hung HTTP request (see RUNBOOK 13a).
set -uo pipefail

WS=<HOST_WORKSPACE>
BENCH="$WS/DeepResearch Bench II/DeepResearch-Bench-II"
RES="$WS/ms-agent/ms-agent/eval/dr_bench/results"
PY="$WS/ms-agent/venv/bin/python"

ARMS=("$@")
if [ ${#ARMS[@]} -eq 0 ]; then
  ARMS=(ms_deepresearch_v2_r1b ms_deepresearch_v2_r2b)
fi

# --dry-run: print the plan and exit. Added after a careless foreground call
# started a real judge run and was killed by the caller's 10-minute timeout
# (the judge is free but slow, and any partial result file blocks a re-score
# because --out_jsonl is append-only).
DRY=0
if [ "${ARMS[0]:-}" = "--dry-run" ]; then
  DRY=1
  ARMS=("${ARMS[@]:1}")
  [ ${#ARMS[@]} -eq 0 ] && ARMS=(ms_deepresearch_v2_r1b ms_deepresearch_v2_r2b)
fi

# Serialize against an already-running judge.
if pgrep -f 'run_evaluation[.]py' >/dev/null 2>&1; then
  echo "[abort] a run_evaluation.py is already running; wait for it (one judge at a time)" >&2
  pgrep -af 'run_evaluation[.]py' >&2
  exit 2
fi

for arm in "${ARMS[@]}"; do
  RAW="$RES/raw_data/${arm}.jsonl"
  OUT="$BENCH/result_${arm}.jsonl"
  if [ ! -s "$RAW" ]; then
    echo "[skip] $arm: no raw jsonl at $RAW"
    continue
  fi
  want=$(grep -c . "$RAW" 2>/dev/null || echo 0)
  stamp=$(date +%H%M%S)
  # The completion bar is the number of REPORT FILES, not raw rows: an arm whose
  # conversion produced fewer idx-*.md than it has raw rows is scorable only on what
  # exists (pf: 6 raw rows, 5 report files -> idx-42 never converted), so demanding
  # the raw count would re-judge it every tick while clobbering good rows (§57).
  have=$(ls "$BENCH/report_${arm}/${arm}"/idx-*.md 2>/dev/null | wc -l | tr -d ' ')
  need=${have:-0}
  if [ "${need:-0}" -eq 0 ]; then need=$want; fi
  if [ "${have:-0}" -lt "$want" ]; then
    echo "[short] $arm: only ${have:-0} report file(s) for $want raw row(s) - scorable set is smaller"
  fi
  # "already judged" must mean "has ok rows", not "the file exists": a result file
  # full of judge errors is NOT a judged arm (see judge_rows.py / RUNBOOK §57).
  if [ -s "$OUT" ]; then
    read -r lines ok err <<<"$("$PY" "$WS/_analysis/judge_rows.py" "$OUT")"
    if [ "${ok:-0}" -ge "$need" ] && [ "$need" -gt 0 ]; then
      echo "[skip] $arm: $lines lines / $ok ok / $err err already at $OUT (complete)"
      continue
    fi
    # Bounded retry.  If an earlier attempt already reached at least as many ok rows,
    # re-judging cannot improve on it (e.g. one idx always trips the long-batch JSON
    # parse retry); keep the BETTER of the two and stop, instead of archiving good
    # rows away every tick.
    prev=$(ls -1 "${OUT%.jsonl}".partial-*.jsonl 2>/dev/null | tail -1)
    if [ -n "$prev" ]; then
      pok=$("$PY" "$WS/_analysis/judge_rows.py" --ok "$prev" 2>/dev/null || echo 0)
      if [ "${pok:-0}" -ge "${ok:-0}" ]; then
        if [ "${pok:-0}" -gt "${ok:-0}" ]; then
          mv -f "$OUT" "${OUT%.jsonl}.worse-${stamp}.jsonl"
          mv -f "$prev" "$OUT"
          echo "[settled] $arm: restored better attempt $prev (ok=$pok) over ok=$ok and treating it as final (need $need)"
        else
          echo "[settled] $arm: $ok ok row(s) did not improve on $prev (ok=$pok); treating it as final (need $need)"
        fi
        continue
      fi
    fi
    # Incomplete or all-error: --out_jsonl is append-only, so archive it aside and
    # let score_arm.sh write a fresh file.  Never judge on top of a partial file.
    mv "$OUT" "${OUT%.jsonl}.partial-${stamp}.jsonl"
    echo "[stale] $arm: $lines lines / $ok ok / $err err -> archived to ${OUT%.jsonl}.partial-${stamp}.jsonl (need $need ok)"
  fi
  echo "=== scoring $arm ($want raw rows) ==="
  if [ "$DRY" = 1 ]; then
    echo "[dry-run] would run: OPENAI_TIMEOUT=300 PYTHONUNBUFFERED=1 bash $WS/_analysis/score_arm.sh $arm"
    continue
  fi
  if OPENAI_TIMEOUT=300 PYTHONUNBUFFERED=1 bash "$WS/_analysis/score_arm.sh" "$arm"; then
    echo "[ok] $arm"
  else
    echo "[fail] $arm (see the log above; partial work stays on disk)"
  fi
done

# The comparison needs at least two arms on disk, and r1pre is the reference we
# already paid for. Prefer the merged r1pre file: the raw scoring pass left idx 2
# as an error row, and re-judging it at chunk_size 2 was merged in by
# finish_idx2.sh -- the error row contains no criteria and would silently shrink
# the matched subset.
R1REF="$BENCH/result_ms_deepresearch_v2_r1_full.jsonl"
[ -s "$R1REF" ] || R1REF="$BENCH/result_ms_deepresearch_v2_r1.jsonl"
for f in "$BENCH/result_ms_deepresearch_v2_baseline.jsonl" "$R1REF"; do
  [ -s "$f" ] || { echo; echo "[note] missing $f -- comparison skipped"; exit 0; }
done

echo
echo "=== matched-subset comparison (only idx present in every listed arm) ==="
ARGS=("baseline=$BENCH/result_ms_deepresearch_v2_baseline.jsonl"
      "r1pre=$R1REF")
for arm in ms_deepresearch_v2_r1b ms_deepresearch_v2_r2b ms_deepresearch_v2_pf ms_deepresearch_v2_bf ms_deepresearch_v2_r3; do
  f="$BENCH/result_${arm}.jsonl"
  [ -s "$f" ] && ARGS+=("${arm#ms_deepresearch_v2_}=$f")
done
"$PY" "$WS/_analysis/four_point.py" "${ARGS[@]}" --first baseline
