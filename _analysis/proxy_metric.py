"""Test whether a cheap, judge-free proxy metric tracks the real DRB-II score.

Proxy: for every rubric criterion, take its distinctive (low document-frequency)
tokens and measure how many of them appear in the produced report.  Average per
task.  Then correlate with the judge's per-task score.

If the correlation is strong, we get an oracle-free iteration loop: an
intervention can be screened on a handful of tasks in minutes instead of
spending days on a full agent arm plus a judge pass.
"""
import json
import os
import re
import sys
from collections import Counter

BENCH = '<HOST_WORKSPACE>/DeepResearch Bench II/DeepResearch-Bench-II'
REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RUNS = {
    'baseline': os.path.join(REPO, 'eval/dr_bench/results/runs_baseline/ms_deepresearch_v2_baseline'),
    'p0': os.path.join(REPO, 'eval/dr_bench/results/runs_p0_v2_20/ms_deepresearch_v2_p0_v2'),
}
RESULTS = {
    'baseline': os.path.join(BENCH, 'result_ms_deepresearch_v2_baseline.jsonl'),
    'p0': os.path.join(BENCH, 'result_ms_deepresearch_v2_p0_v2_20.jsonl'),
}
DIMS = ('info_recall', 'analysis', 'presentation')

WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-']{4,}")
CJK_RE = re.compile(r'[\u4e00-\u9fff]{2,6}')
STOP = set('''about above after again against because been before being below between both
during each other over same some such than that their them then there these they this those
through under until very were what when where which while with within without would could
should shall must also more most much many only other into from have has had does did doing
report reports research study studies data source sources according based used using
'''.split())


def tokens(text):
    out = []
    for word in WORD_RE.findall(text):
        word = word.lower()
        if word not in STOP and not word.isdigit():
            out.append(word)
    for run in CJK_RE.findall(text):
        if len(run) >= 2:
            out.append(run)
    return out


def load_criteria():
    items = []
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = int(obj['idx'])
            rubric = obj['content']['rubric']
            for dim in DIMS:
                for text in rubric.get(dim, []):
                    items.append((idx, dim, text))
    return items


def load_scores(path):
    """model -> idx -> {'total': rate, dim -> rate}"""
    out = {}
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            model = obj.get('model')
            idx = obj.get('idx')
            scores = (obj.get('result') or {}).get('scores') or {}
            ones = total = 0
            per_dim = {}
            for dim, items in scores.items():
                d_ones = d_total = 0
                for _crit, payload in items.items():
                    score = payload.get('score')
                    d_total += 1
                    if score == 1:
                        d_ones += 1
                per_dim[dim] = d_ones / d_total if d_total else 0.0
                ones += d_ones
                total += d_total
            out.setdefault(model, {})[idx] = {
                'total': ones / total if total else 0.0,
                'dims': per_dim,
                'n': total,
            }
    return out


def load_report(model, task_id):
    work = os.path.join(RUNS[model], task_id)
    for cand in (os.path.join(work, 'reports/report.md'),
                 os.path.join(work, 'final_report.md')):
        if os.path.isfile(cand):
            with open(cand, encoding='utf-8', errors='ignore') as handle:
                return handle.read().lower()
    return ''


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0, 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx <= 0 or syy <= 0:
        return 0.0, 0.0
    r = sxy / (sxx ** 0.5 * syy ** 0.5)
    t = r * ((n - 2) / max(1e-12, 1 - r * r)) ** 0.5
    return r, t


def main():
    items = load_criteria()
    df = Counter()
    for _idx, _dim, text in items:
        for token in set(tokens(text)):
            df[token] += 1
    max_df = int(sys.argv[1]) if len(sys.argv) > 1 else 5

    idx_to_task = {}
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if line:
                obj = json.loads(line)
                idx_to_task[int(obj['idx'])] = obj['id']

    by_idx = {}
    for idx, dim, text in items:
        rare = [t for t in set(tokens(text)) if df[t] <= max_df]
        by_idx.setdefault(idx, []).append((dim, rare))

    for model in ('baseline', 'p0'):
        if model not in RUNS or not os.path.isdir(RUNS[model]):
            print(f'{model}: run dir missing, skipped')
            continue
        scores = load_scores(RESULTS[model]).get('ms_deepresearch_v2_' + model, {})
        if not scores:
            # model column name differs between arms
            all_scores = load_scores(RESULTS[model])
            for key, val in all_scores.items():
                if 'baseline' in key or 'p0' in key:
                    scores = val
                    break
        xs, ys, skipped = [], [], 0
        per_dim_x = {d: [] for d in DIMS}
        per_dim_y = {d: [] for d in DIMS}
        for idx, entries in sorted(by_idx.items()):
            if idx not in scores:
                skipped += 1
                continue
            report = load_report(model, idx_to_task[idx])
            if not report:
                skipped += 1
                continue
            fracs, dim_fracs = [], {d: [] for d in DIMS}
            for dim, rare in entries:
                if not rare:
                    continue
                frac = sum(1 for t in rare if t in report) / len(rare)
                fracs.append(frac)
                dim_fracs[dim].append(frac)
            if not fracs:
                continue
            xs.append(sum(fracs) / len(fracs))
            ys.append(scores[idx]['total'])
            for d in DIMS:
                if dim_fracs[d]:
                    per_dim_x[d].append(sum(dim_fracs[d]) / len(dim_fracs[d]))
                    per_dim_y[d].append(scores[idx]['dims'].get(d, 0.0))
        r, t = pearson(xs, ys)
        print(f'{model}: n={len(xs)} skipped={skipped}  proxy mean={sum(xs)/max(1,len(xs)):.4f} '
              f'score mean={sum(ys)/max(1,len(ys)):.4f}  r(proxy,total)={r:+.4f} (t={t:+.2f})')
        for d in DIMS:
            if len(per_dim_x[d]) >= 3:
                rd, td = pearson(per_dim_x[d], per_dim_y[d])
                print(f'    {d:14s} n={len(per_dim_x[d]):3d}  r={rd:+.4f} (t={td:+.2f})')


if __name__ == '__main__':
    main()
