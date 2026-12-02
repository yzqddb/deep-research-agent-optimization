#!/usr/bin/env bash
# launch_round.sh <r1|r2> <limit> <workers>
# Starts one bounded round for one arm. Round = "the first <limit> tasks in the query
# file", minus the ones already present in that arm's raw jsonl (runner skips those).
# Both arms must use the SAME limit to stay a matched subset.
#
# NOTE: work_root is derived from the ARM NAME (runs_r1 / runs_r2), never from the
# limit. An earlier revision used runs_$limit and scattered artifacts into runs_20
# and runs_2 -- do not reintroduce that.
set -euo pipefail
B=<HOST_WORKSPACE>
PY=$B/ms-agent/venv/bin/python
# Query file: defaults to the full 132-task file, but a mechanism-mass-selected
# subset may be passed via QUERY_FILE=<path>.  The runner takes the first
# --limit rows, so for a subset file the limit equals the row count.  The
# converter maps rows back to canonical idx by task id, so judged output stays
# comparable with the baseline however the subset was selected.
Q=${QUERY_FILE:-$B/_pilot/drb2_query.jsonl}
ARM=${1:-}; LIMIT=${2:-}; WORKERS=${3:-}
case "$ARM" in
  r1)  REPO=$B/ms-agent/ms-agent;        MODEL=ms_deepresearch_v2_r1;  ROOT=runs_r1 ;;
  r2)  REPO=$B/ms-agent-r2;              MODEL=ms_deepresearch_v2_r2;  ROOT=runs_r2 ;;
  r1b) REPO=$B/ms-agent/ms-agent;        MODEL=ms_deepresearch_v2_r1b; ROOT=runs_r1b ;;
  r2b) REPO=$B/ms-agent-r2;              MODEL=ms_deepresearch_v2_r2b; ROOT=runs_r2b ;;
  bf)  REPO=$B/ms-agent-bf;              MODEL=ms_deepresearch_v2_bf;  ROOT=runs_bf ;;
  pf)  REPO=$B/ms-agent-pf;              MODEL=ms_deepresearch_v2_pf;  ROOT=runs_pf ;;
  r4)  REPO=$B/ms-agent-r4;              MODEL=ms_deepresearch_v2_r4;  ROOT=runs_r4 ;;
  r3)  REPO=$B/ms-agent-r3;              MODEL=ms_deepresearch_v2_r3;  ROOT=runs_r3 ;;
  r5)  REPO=$B/ms-agent-r5;              MODEL=ms_deepresearch_v2_r5;  ROOT=runs_r5 ;;
  r6)  REPO=$B/ms-agent-r6;              MODEL=ms_deepresearch_v2_r6;  ROOT=runs_r6 ;;
  # CONFIRMATION ARM for r6.  Same tree as r6 (the prose-aware assertion worklist), but run
  # on the analysis6 subset instead of compliance6, so it pairs against base6a -- a matched
  # reference that ALREADY EXISTS on exactly those tasks (bf tree = baseline prompts + the
  # non-prompt patches).  That makes this a true second-subset replication of the only signed
  # result (+0.0616 on n=6) for the price of ONE arm (6 tasks) instead of two.
  #   launch: QUERY_FILE=$B/_pilot/query_analysis6.jsonl bash _analysis/launch_round.sh r6a 6 3
  r6a) REPO=$B/ms-agent-r6;              MODEL=ms_deepresearch_v2_r6a; ROOT=runs_r6a ;;
  # THE FULL-SET TEST OF THE ONLY SIGNED LEAD.  r7 = r6's assertion worklist with the
  # prose-extraction extension DISABLED.  Why disabled: the single-variable head-to-head
  # says the extension HURT -- `r6 vs r5` = -0.0383 SIGNED (4 tasks worse / 2 better), and
  # r5 (bullets only) is also the best of the three on comply6.  Everything else in the
  # tree is r6; the only edit is `sentence_fallback: bool = True -> False` in
  # projects/deep_research/v2/tools/report_tool.py (verified offline: prose sentences are
  # no longer extracted, `build_assertion_worklist` still importable).
  # Run over all 132 tasks so it pairs against baseline_cs8 -- the SAME chunk_size-8
  # reference, which removes the section-77 protocol confound from the comparison.
  #   launch: bash _analysis/launch_round.sh r7 132 6
  r7)  REPO=$B/ms-agent-r7;              MODEL=ms_deepresearch_v2_r7;  ROOT=runs_r7 ;;
  # Matched-reference arms.  Two traps explain why the tree is ms-agent-bf and NOT
  # ms-agent/ms-agent:
  #   (1) THE TREE NAMED LIKE THE BASELINE IS NOT THE BASELINE TREE.  baseline ran 11-18
  #       11:04-11:37; the R1 prompts then landed in ms-agent/ms-agent on 11-19 13:0x-13:27,
  #       so that tree is now the R1 tree (its prompts are bigger: thinking.txt 19013 vs
  #       bf's 17158, reporter gpt5.txt 20368 vs 15352).  Check mtimes of every patched
  #       file against the round's window before you call a tree a reference.
  #   (2) ms-agent-bf is the tree that isolates the confound: baseline prompts (verified --
  #       no "Enumerate before you search" / "Exhaustive Assertion" markers) PLUS every
  #       non-prompt patch that landed after the baseline round (the bundle fix in
  #       report_tool.py, byte-identical to ms-agent/ms-agent's, and the workflow guard in
  #       reporter_callback.py).  Every arm r1b/r2b/r3/r5/r6/pf carries those patches too, so
  #       (arm - base6) cancels them and leaves the arm's own change, while
  #       (base6 - baseline) prices the patches themselves on the same task subset.
  base6c) REPO=$B/ms-agent-bf;     MODEL=ms_deepresearch_v2_base6c; ROOT=runs_base6c ;;
  base6a) REPO=$B/ms-agent-bf;     MODEL=ms_deepresearch_v2_base6a; ROOT=runs_base6a ;;
  *)  echo "usage: launch_round.sh <r1|r2|r1b|r2b|bf|pf|r3|r4|r5|r6|r6a|r7|base6c|base6a> <limit> <workers>" >&2; exit 2 ;;
esac
RES=$B/ms-agent/ms-agent/eval/dr_bench/results   # both arms share one results tree
KEYFILE=$REPO/.tavily_key
[ -s "$KEYFILE" ] || { echo "FATAL: $KEYFILE missing/empty -- refusing to start ($ARM would burn the fallback key)" >&2; exit 3; }
LOG=$B/_pilot/${ARM}_round_limit${LIMIT}.log
[ -e "$LOG" ] && { echo "FATAL: $LOG exists -- refusing to clobber a previous round's log" >&2; exit 4; }
if [ -s "$B/ms-agent/ms-agent/.tavily_key" ] && [ -s "$B/ms-agent-r2/.tavily_key" ] && \
   cmp -s "$B/ms-agent/ms-agent/.tavily_key" "$B/ms-agent-r2/.tavily_key"; then
  echo "FATAL: both arms point at the same key" >&2; exit 5
fi
cd "$REPO"
nohup bash -c "
cd $REPO; set -a; . .env; set +a
export TAVILY_API_KEY=\$(cat $KEYFILE)          # belt and braces: searcher.yaml expands <TAVILY_API_KEY> at load time
cd $REPO; exec $PY -u projects/deep_research/v2/eval/dr_bench_runner.py \
  --query_file   $Q \
  --output_jsonl $RES/raw_data/$MODEL.jsonl \
  --model_name   $MODEL \
  --config       projects/deep_research/v2/researcher.yaml \
  --work_root    $RES/$ROOT \
  --limit $LIMIT --workers $WORKERS --trust_remote_code --stream_subprocess_output
" > "$LOG" 2>&1 &
echo "started $ARM limit=$LIMIT workers=$WORKERS pid=$! log=$LOG"
