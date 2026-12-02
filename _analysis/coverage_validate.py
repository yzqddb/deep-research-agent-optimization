"""Validate the deterministic fact-coverage gate against existing benchmark arms.

For every arm we compute, per task:
  coverage = asserted_facts / assertable_facts  (see callbacks/fact_coverage.py)
and correlate it with the judge's per-task score, so we can tell whether the
gate measures something the rubric actually rewards BEFORE spending days of
agent compute on an intervention.
"""
import json
import os
import statistics
import sys

BENCH = '<HOST_WORKSPACE>/DeepResearch Bench II/DeepResearch-Bench-II'
REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RESULTS = os.path.join(REPO, 'eval/dr_bench/results')
OUT = '<HOST_WORKSPACE>/_analysis/coverage_validate.json'

sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, 'projects/deep_research/v2'))

from callbacks.fact_coverage import evaluate  # noqa: E402

ARMS = {
    'baseline': ('runs_baseline/ms_deepresearch_v2_baseline',
                 'result_ms_deepresearch_v2_baseline.jsonl'),
    'p0_v2_20': ('runs_p0_v2_20/ms_deepresearch_v2_p0_v2',
                 'result_ms_deepresearch_v2_p0_v2_20.jsonl'),
}


def load_task_ids():
    mapping = {}
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as handle:
        for line in handle:
            obj = json.loads(line)
            mapping[int(obj['idx'])] = obj['id']
    return mapping


def load_scores(path):
    scores = {}
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = int(obj['idx'])
            dims = (obj.get('result') or {}).get('scores') or {}
            ones = total = 0
            per_dim = {}
            for dim, items in dims.items():
                if not isinstance(items, dict):
                    continue
                d_ones = sum(1 for v in items.values()
                             if isinstance(v, dict) and v.get('score') == 1)
                per_dim[dim] = d_ones / len(items) if items else 0.0
                ones += d_ones
                total += len(items)
            scores[idx] = {
                'total': ones / total if total else 0.0,
                'items': total,
                'per_dim': per_dim,
            }
    return scores


def read_report(task_dir):
    for rel in (('reports', 'report.md'), ('final_report.md',)):
        path = os.path.join(task_dir, *rel)
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as handle:
                return handle.read(), os.path.join(*rel)
    return None, None


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return float('nan'), float('nan')
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs) ** 0.5
    dy = sum((y - my) ** 2 for y in ys) ** 0.5
    if dx == 0 or dy == 0:
        return float('nan'), float('nan')
    r = num / (dx * dy)
    t = r * ((n - 2) / max(1e-9, 1 - r * r)) ** 0.5
    return r, t


def main():
    task_ids = load_task_ids()
    report = {}
    for arm, (run_rel, result_file) in ARMS.items():
        run_root = os.path.join(RESULTS, run_rel)
        scores = load_scores(os.path.join(BENCH, result_file))
        rows = []
        for idx, task_id in sorted(task_ids.items()):
            task_dir = os.path.join(run_root, task_id)
            if not os.path.isdir(task_dir):
                continue
            text, source = read_report(task_dir)
            if text is None:
                rows.append({'idx': idx, 'task_id': task_id, 'error': 'no report'})
                continue
            try:
                result = evaluate(task_dir, text)
            except Exception as exc:  # noqa: BLE001
                rows.append({'idx': idx, 'task_id': task_id,
                             'error': f'{type(exc).__name__}: {exc}'})
                continue
            score = scores.get(idx, {})
            rows.append({
                'idx': idx,
                'task_id': task_id,
                'report_source': source,
                'report_chars': len(text),
                'coverage': result['coverage'],
                'facts_total': result['facts_total'],
                'facts_missing': result['facts_missing'],
                'notes_considered': result['notes_considered'],
                'notes_selected': result['notes_selected'],
                'score_total': score.get('total'),
                'score_items': score.get('items'),
                'score_dims': score.get('per_dim'),
            })
        ok = [r for r in rows if 'coverage' in r and r.get('score_total') is not None]
        cov = [r['coverage'] for r in ok]
        tot = [r['score_total'] for r in ok]
        r_all, t_all = pearson(cov, tot)
        summary = {
            'n_tasks_ok': len(ok),
            'n_errors': len(rows) - len(ok),
            'coverage_mean': statistics.mean(cov) if cov else None,
            'coverage_min': min(cov) if cov else None,
            'coverage_max': max(cov) if cov else None,
            'score_mean': statistics.mean(tot) if tot else None,
            'pearson_r': r_all,
            'pearson_t': t_all,
            'facts_total_sum': sum(r['facts_total'] for r in ok),
            'facts_missing_sum': sum(r['facts_missing'] for r in ok),
        }
        report[arm] = {'summary': summary, 'rows': rows}
        print(f'== {arm}: n={len(ok)} err={len(rows) - len(ok)} '
              f'coverage_mean={summary["coverage_mean"]:.4f} '
              f'score_mean={summary["score_mean"]:.4f} '
              f'r={r_all:.4f} (t={t_all:.2f})')
        print(f'   facts total={summary["facts_total_sum"]} '
              f'missing={summary["facts_missing_sum"]} '
              f'({summary["facts_missing_sum"] / max(1, summary["facts_total_sum"]):.1%})')

    with open(OUT, 'w', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
