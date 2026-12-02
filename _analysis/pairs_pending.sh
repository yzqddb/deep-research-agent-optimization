#!/usr/bin/env bash
# Runs every arm pairing that becomes possible once the in-flight arms are judged.
#
# Why this exists: four arms are running or queued (pf, r6, base6c, base6a) and each one has a
# *specific* reference arm.  Doing the pairing by hand after the fact is how the wrong reference
# gets used (see RUNBOOK §52 / PLAYBOOK §7t).  This script only runs a pairing when BOTH judged
# files exist, and it prints which pairings it skipped and why.
#
# Pairings, and what each one buys:
#   r5      vs base6c   -- r5's intervention, with the patch set cancelled
#   r6      vs base6c   -- r6's intervention (r6 = r5 + extractor fix, same 6 tasks)
#   r6      vs r5       -- the single-variable extractor comparison, no reference arm needed
#   pf      vs base6a   -- pf's honesty-rule fix, with the patch set cancelled
#   base6c  vs baseline -- the patch set alone (this is the number that was missing all along)
#   base6a  vs baseline -- same, on the second 6-task subset
#
# Usage: bash _analysis/pairs_pending.sh            # report what can run, run it
#        DRY=1 bash _analysis/pairs_pending.sh      # only report
set -uo pipefail

B=<HOST_WORKSPACE>
A=$B/_analysis
BT="$B/DeepResearch Bench II/DeepResearch-Bench-II"
PY=$B/ms-agent/venv/bin/python
DRY=${DRY:-0}

res() { echo "$BT/result_ms_deepresearch_v2_$1.jsonl"; }
have() { [ -s "$(res "$1")" ]; }

run() {
  local desc="$1"; shift
  echo
  echo "=============================================================="
  echo "== $desc"
  echo "=============================================================="
  if [ "$DRY" = "1" ]; then echo "(dry run) $PY $A/four_point.py $*"; return 0; fi
  "$PY" "$A/four_point.py" "$@"
}

echo "judged files:"
for arm in baseline r1 r1b r2b r3 r5 r6 pf base6c base6a; do
  if have "$arm"; then
    printf '  %-10s %4s rows\n' "$arm" "$(wc -l < "$(res "$arm")" | tr -d ' ')"
  else
    printf '  %-10s (not judged yet)\n' "$arm"
  fi
done

if have r5 && have base6c; then
  run "r5 vs base6c  (compliance-6 subset; patch set cancelled)" \
      "baseline=$(res baseline)" "base6c=$(res base6c)" "r5=$(res r5)" --first base6c
else
  echo; echo "skip: r5 vs base6c (need r5 + base6c judged)"
fi

if have r6 && have base6c; then
  run "r6 vs base6c  (compliance-6 subset; patch set cancelled)" \
      "baseline=$(res baseline)" "base6c=$(res base6c)" "r6=$(res r6)" --first base6c
else
  echo; echo "skip: r6 vs base6c (need r6 + base6c judged)"
fi

if have r6 && have r5; then
  run "r6 vs r5  (single variable: the extractor fix; same 6 tasks)" \
      "r5=$(res r5)" "r6=$(res r6)" --first r5
else
  echo; echo "skip: r6 vs r5 (need both judged)"
fi

if have pf && have base6a; then
  run "pf vs base6a  (analysis-6 subset; patch set cancelled)" \
      "baseline=$(res baseline)" "base6a=$(res base6a)" "pf=$(res pf)" --first base6a
else
  echo; echo "skip: pf vs base6a (need pf + base6a judged)"
fi

if have base6c; then
  run "base6c vs baseline  (the patch set alone, compliance-6 subset)" \
      "baseline=$(res baseline)" "base6c=$(res base6c)" --first baseline
else
  echo; echo "skip: base6c vs baseline (need base6c judged)"
fi

if have base6a; then
  run "base6a vs baseline  (the patch set alone, analysis-6 subset)" \
      "baseline=$(res baseline)" "base6a=$(res base6a)" --first baseline
else
  echo; echo "skip: base6a vs baseline (need base6a judged)"
fi
