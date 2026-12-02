#!/usr/bin/env bash
# Judge a SUBSET of one arm, for two purposes:
#   1. de-risk the end-to-end judge path long before the 132-task arm finishes;
#   2. get an early, comparable read-out on the first tasks that complete.
#
#   judge_subset.sh <raw_jsonl_path> <arm_name> <n_first> [extra_idx_csv]
#
# Writes, inside the bench repo:
#   report_subset_<arm>/<arm>/idx-<N>.md   (only the selected tasks)
#   result_subset_<arm>.jsonl              (fresh file every run)
# and prints a per-idx per-dimension table next to the baseline's own judge values,
# so a wrong harness shows up immediately as a mismatch on baseline re-runs.
#
# Why a copy instead of a filter: run_evaluation.py builds its work list from the
# files under --pdf_dir/<model>/, not from the tasks jsonl, so the only way to judge
# fewer tasks is to expose fewer files.
set -euo pipefail

RAW="${1:?usage: judge_subset.sh <raw_jsonl> <arm> <n_first> [extra_idx_csv]}"
ARM="${2:?arm name, e.g. ms_deepresearch_v2_r1}"
N="${3:-2}"
EXTRA="${4:-}"

WS=<HOST_WORKSPACE>
BENCH="$WS/DeepResearch Bench II/DeepResearch-Bench-II"
PY="$WS/ms-agent/venv/bin/python"

[ -f "$RAW" ] || { echo "missing raw jsonl: $RAW" >&2; exit 1; }

cd "$BENCH"
rm -rf "report_subset_${ARM}" "result_subset_${ARM}.jsonl"
mkdir -p "report_subset_${ARM}/${ARM}"

echo "[1/3] convert $(basename "$RAW") -> report_subset_${ARM}/${ARM}/"
"$PY" convert_dr_output.py \
  --input "$RAW" \
  --tasks tasks_and_rubrics.jsonl \
  --output_dir "report_subset_${ARM}/${ARM}" >/dev/null

# keep idx-1..idx-N plus any explicitly requested idx values
"$PY" - "$ARM" "$N" "$EXTRA" <<'PY'
import glob, os, re, shutil, sys
arm, n, extra = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d = os.path.join('report_subset_%s' % arm, arm)
keep = set(range(1, n + 1))
for token in extra.split(','):
    token = token.strip()
    if token:
        keep.add(int(token))
files = sorted(glob.glob(os.path.join(d, 'idx-*.md')),
               key=lambda p: int(re.search(r'idx-(\d+)', p).group(1)))
kept = []
for path in files:
    idx = int(re.search(r'idx-(\d+)', path).group(1))
    if idx in keep:
        kept.append(idx)
    else:
        os.remove(path)
print('   kept idx:', kept)
PY

echo "[2/3] judge subset (chunk_size=8, max_workers=5) -> result_subset_${ARM}.jsonl"
"$PY" run_evaluation.py \
  --pdf_dir "report_subset_${ARM}" \
  --out_jsonl "result_subset_${ARM}.jsonl" \
  --tasks_jsonl tasks_and_rubrics.jsonl \
  --chunk_size 8 \
  --max_workers 5 \
  --log_file "run_eval_subset_${ARM}.log" >/dev/null

echo "[3/3] subset scores vs baseline"
"$PY" - "$ARM" "$WS" <<'PY'
import json, os, sys
arm, ws = sys.argv[1], sys.argv[2]
bench = os.path.join(ws, 'DeepResearch Bench II', 'DeepResearch-Bench-II')
DIM_MAP = [('info_recall', 'inforecall'), ('analysis', 'analysis'),
           ('presentation', 'presentation')]

def load(path):
    """idx -> result payload, for one judged arm."""
    out = {}
    if not os.path.isfile(path):
        return out
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        out[int(obj['idx'])] = obj['result']
    return out

def rates(result):
    """The official aggregate_scores.py metric: the fraction of rubric items
    scored exactly 1. Scores live at result['scores'][dim][criterion]['score']
    and take values in {-1, 0, 1}; `total` pools every criterion."""
    scores = (result or {}).get('scores') or {}
    per_dim = {}
    ones = items = 0
    for json_key, out_key in DIM_MAP:
        dim = scores.get(json_key)
        vals = []
        if isinstance(dim, dict):
            for item in dim.values():
                if isinstance(item, dict) and isinstance(item.get('score'), (int, float)):
                    vals.append(item['score'])
        if vals:
            per_dim[out_key] = sum(1 for s in vals if s == 1) / float(len(vals))
        ones += sum(1 for s in vals if s == 1)
        items += len(vals)
    per_dim['total'] = (ones / float(items)) if items else None
    return per_dim

sub = load(os.path.join(bench, 'result_subset_%s.jsonl' % arm))
base = load(os.path.join(bench, 'result_ms_deepresearch_v2_baseline.jsonl'))

print('%-6s %-9s %-9s %-9s | %-9s %-9s %s'
      % ('idx', 'total', 'inforec', 'analysis', 'base_tot', 'base_inf', 'delta_tot'))
tot = {'sub': 0.0, 'base': 0.0, 'n': 0}
for idx in sorted(sub):
    sub_rates = rates(sub[idx])
    base_rates = rates(base[idx]) if idx in base else {}
    s_sub = sub_rates.get('total')
    s_base = base_rates.get('total')
    if s_sub is None:
        print('%-6d %s' % (idx, 'no scoreable items'))
        continue
    delta = '' if s_base is None else '%+.4f' % (s_sub - s_base)
    print('%-6d %-9.4f %-9s %-9s | %-9s %-9s %s' % (
        idx,
        s_sub,
        '' if sub_rates.get('inforecall') is None else '%.4f' % sub_rates['inforecall'],
        '' if sub_rates.get('analysis') is None else '%.4f' % sub_rates['analysis'],
        '-' if s_base is None else '%.4f' % s_base,
        '-' if base_rates.get('inforecall') is None else '%.4f' % base_rates['inforecall'],
        delta))
    tot['sub'] += s_sub
    if s_base is not None:
        tot['base'] += s_base
        tot['n'] += 1
if tot['n']:
    print('\npaired mean over %d task(s): subset %.4f   baseline %.4f   delta %+.4f'
          % (tot['n'], tot['sub'] / tot['n'], tot['base'] / tot['n'],
             (tot['sub'] - tot['base']) / tot['n']))
print('(metric = fraction of rubric items scored exactly 1; baseline file: '
      'result_ms_deepresearch_v2_baseline.jsonl)')
PY
