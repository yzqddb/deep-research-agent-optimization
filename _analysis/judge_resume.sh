#!/usr/bin/env bash
# Resumable driver for DeepResearch-Bench-II judging.
#
#   judge_resume.sh <source_report_dir> <out_jsonl> [slice_size] [workers]
#
# Why this exists: run_evaluation.py keeps every result in memory and only opens
# --out_jsonl ("a") after *all* items are processed (see its lines 585-595), and
# it has no existing-id/skip logic. So one interruption (a night shutdown) throws
# away the entire run, and a blind restart appends duplicate rows. This driver
# slices the idx set and invokes the judge once per slice, so the smallest unit
# that survives a kill is one slice; re-running the driver skips the idx that are
# already present in <out_jsonl>.
#
# Env knobs: MAX_SLICES=0 (all), DRY_RUN=0.
set -uo pipefail

B=<HOST_WORKSPACE>
BT="$B/DeepResearch Bench II/DeepResearch-Bench-II"
PY=$B/ms-agent/venv/bin/python

SRC=${1:?usage: judge_resume.sh <source_report_dir> <out_jsonl> [slice_size] [workers]}
OUT=${2:?usage: judge_resume.sh <source_report_dir> <out_jsonl> [slice_size] [workers]}
SLICE=${3:-12}
WORKERS=${4:-3}
MAX_SLICES=${MAX_SLICES:-0}
DRY_RUN=${DRY_RUN:-0}

TASKS="$BT/tasks_and_rubrics.jsonl"
MODEL=$(basename "$SRC")
WORK="$BT/_judge_slices"
mkdir -p "$WORK"
cd "$BT" || exit 1

if [ ! -d "$SRC" ]; then echo "no such source dir: $SRC" >&2; exit 1; fi

done_idx=$("$PY" - "$OUT" <<'PYEOF'
import json, sys, os
p = sys.argv[1]
s = set()
if os.path.exists(p):
    for ln in open(p, encoding='utf-8', errors='ignore'):
        ln = ln.strip()
        if not ln:
            continue
        try:
            o = json.loads(ln)
        except Exception:
            continue
        if isinstance(o, dict) and o.get('idx') is not None:
            r = o.get('result')
            if isinstance(r, dict) and r.get('error'):
                # An error row is NOT a judgement (e.g. "batch 1 failed after 10
                # retries" under endpoint contention). Counting it as done would
                # lock that idx out of every future resume, forever.
                continue
            s.add(int(o['idx']))
print(' '.join(str(i) for i in sorted(s)))
PYEOF
)
echo "[resume] $OUT already holds: ${done_idx:-<nothing>}"

todo=$("$PY" - "$SRC" "$done_idx" <<'PYEOF'
import os, re, sys
src, done = sys.argv[1], set(int(x) for x in sys.argv[2].split())
idx = sorted(int(m.group(1)) for m in
             (re.match(r'^idx-(\d+)\.md$', n) for n in os.listdir(src)) if m)
print(' '.join(str(i) for i in idx if i not in done))
PYEOF
)
if [ -z "$todo" ]; then echo "[resume] nothing to do"; exit 0; fi
n_todo=$(echo "$todo" | wc -w)
echo "[resume] to judge: $n_todo idx (slice=$SLICE workers=$WORKERS)"

slice_no=0
batch=""
flush() {
    [ -z "$batch" ] && return 0
    slice_no=$((slice_no + 1))
    if [ "$MAX_SLICES" != "0" ] && [ "$slice_no" -gt "$MAX_SLICES" ]; then
        echo "[stop] MAX_SLICES=$MAX_SLICES reached"; exit 0
    fi
    d="$WORK/${MODEL}__s${slice_no}"
    rm -rf "$d"; mkdir -p "$d/$MODEL"
    for i in $batch; do ln "$SRC/idx-$i.md" "$d/$MODEL/idx-$i.md"; done
    "$PY" - "$TASKS" "$WORK/tasks_s${slice_no}.jsonl" "$batch" <<'PYEOF'
import json, sys
tasks, outp, batch = sys.argv[1], sys.argv[2], sys.argv[3]
want = {int(x) for x in batch.split()}
kept = 0
with open(tasks, encoding='utf-8') as f, open(outp, 'w', encoding='utf-8') as g:
    for ln in f:
        ln = ln.strip()
        if not ln:
            continue
        o = json.loads(ln)
        if o.get('idx') is None:
            continue
        if int(o['idx']) in want:
            g.write(json.dumps(o, ensure_ascii=False) + '\n'); kept += 1
print('[slice] %d idx: %s  (tasks rows: %d)' % (len(want), batch, kept), flush=True)
PYEOF
    if [ "$DRY_RUN" != "0" ]; then echo "[dry-run] would judge $d"; batch=""; return 0; fi
    log="$WORK/s${slice_no}.log"
    "$PY" run_evaluation.py --pdf_dir "$d" --out_jsonl "$OUT" \
        --tasks_jsonl "$WORK/tasks_s${slice_no}.jsonl" \
        --chunk_size 8 --max_workers "$WORKERS" --log_file "$log"
    # run_evaluation.py exits 0 even when items fail, so verify the append.
    got=$("$PY" - "$OUT" "$batch" <<'PYEOF'
import json, os, sys
p, batch = sys.argv[1], {int(x) for x in sys.argv[2].split()}
have = set()
if os.path.exists(p):
    for ln in open(p, encoding='utf-8', errors='ignore'):
        ln = ln.strip()
        if not ln:
            continue
        try:
            o = json.loads(ln)
        except Exception:
            continue
        if isinstance(o, dict) and o.get('idx') is not None:
            have.add(int(o['idx']))
print(len(batch & have))
PYEOF
)
    echo "[slice $slice_no] appended $got of $(echo "$batch" | wc -w) idx to $(basename "$OUT") (log: $log)"
    batch=""
    return 0
}

for i in $todo; do
    batch="$batch $i"
    [ "$(echo $batch | wc -w)" -ge "$SLICE" ] && flush
done
flush
echo "[done] $OUT now holds $("$PY" -c "
import json,sys,os
p='$OUT'; s=set()
if os.path.exists(p):
    for ln in open(p,encoding='utf-8',errors='ignore'):
        ln=ln.strip()
        if not ln: continue
        try: o=json.loads(ln)
        except Exception: continue
        if isinstance(o,dict) and o.get('idx') is not None:
            r=o.get('result')
            if isinstance(r,dict) and r.get('error'): continue
            s.add(int(o['idx']))
print(len(s))") distinct idx"
