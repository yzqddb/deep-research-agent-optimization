"""Validate the assertion-coverage metric against the judge's scores.

For both arms (baseline, p0_v2_20) compute per-task assertion coverage from the
evidence notes and the report text, then correlate with the judge's per-task
total / info_recall rate. Only a metric that tracks the score is worth wiring in
as a reporter gate.
"""
from __future__ import annotations

import json
import math
import os
import sys

BENCH = '<HOST_WORKSPACE>/DeepResearch Bench II/DeepResearch-Bench-II'
REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RESULTS = os.path.join(REPO, 'eval/dr_bench/results')

sys.path.insert(0, os.path.join(REPO, 'projects/deep_research/v2'))
from callbacks.assertion_audit import evaluate, load_notes, load_report  # noqa: E402

ARMS = [
    ('baseline', os.path.join(RESULTS, 'runs_baseline/ms_deepresearch_v2_baseline'),
     os.path.join(BENCH, 'result_ms_deepresearch_v2_baseline.jsonl')),
    ('p0_v2_20', os.path.join(RESULTS, 'runs_p0_v2_20/ms_deepresearch_v2_p0_v2'),
     os.path.join(BENCH, 'result_ms_deepresearch_v2_p0_v2_20.jsonl')),
]


def load_task_index():
    idx_to_task = {}
    with open(os.path.join(BENCH, 'tasks_and_rubrics.jsonl'), encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx_to_task[int(obj['idx'])] = obj['id']
    return idx_to_task


def load_scores(path):
    per_task = {}
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            scores = (obj.get('result') or {}).get('scores') or {}
            ones = items = ir_ones = ir_items = 0
            for dim, criteria in scores.items():
                for _text, payload in criteria.items():
                    if not isinstance(payload, dict):
                        continue
                    items += 1
                    if dim == 'info_recall':
                        ir_items += 1
                    if payload.get('score') == 1:
                        ones += 1
                        if dim == 'info_recall':
                            ir_ones += 1
            if items:
                per_task[int(obj['idx'])] = {
                    'total': ones / items,
                    'info_recall': (ir_ones / ir_items) if ir_items else None,
                }
    return per_task


def pearson(xs, ys):
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    n = len(pairs)
    if n < 3:
        return None, None, n
    mx = sum(p[0] for p in pairs) / n
    my = sum(p[1] for p in pairs) / n
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pairs)
    sxx = sum((p[0] - mx) ** 2 for p in pairs)
    syy = sum((p[1] - my) ** 2 for p in pairs)
    if sxx <= 0 or syy <= 0:
        return None, None, n
    r = sxy / math.sqrt(sxx * syy)
    t = r * math.sqrt((n - 2) / max(1e-12, 1 - r * r))
    return r, t, n


def main():
    idx_to_task = load_task_index()
    out = {}
    for arm, run_dir, result_path in ARMS:
        scores = load_scores(result_path)
        rows = []
        for idx, task_id in sorted(idx_to_task.items()):
            work = os.path.join(run_dir, task_id)
            if not os.path.isdir(work):
                continue
            notes = load_notes(work)
            report = load_report(work)
            if not notes or not report:
                continue
            result = evaluate(notes, report)
            score = scores.get(idx)
            if not score or result['coverage'] is None:
                continue
            rows.append({
                'idx': idx,
                'task_id': task_id,
                'coverage': result['coverage'],
                'facts_total': result['facts_total'],
                'facts_missing': result['facts_missing'],
                'value_cov': (result['by_kind']['value']['asserted'] /
                              result['by_kind']['value']['total'])
                if result['by_kind']['value']['total'] else None,
                'entity_cov': (result['by_kind']['entity']['asserted'] /
                               result['by_kind']['entity']['total'])
                if result['by_kind']['entity']['total'] else None,
                'score': score['total'],
                'info_recall': score['info_recall'],
            })
        cov = [r['coverage'] for r in rows]
        vcov = [r['value_cov'] for r in rows]
        ecov = [r['entity_cov'] for r in rows]
        sc = [r['score'] for r in rows]
        ir = [r['info_recall'] for r in rows]
        out[arm] = {
            'n': len(rows),
            'coverage_mean': sum(cov) / len(cov) if cov else None,
            'score_mean': sum(sc) / len(sc) if sc else None,
            'r_coverage_vs_total': pearson(cov, sc),
            'r_coverage_vs_info_recall': pearson(cov, ir),
            'r_value_cov_vs_info_recall': pearson(vcov, sc),
            'r_entity_cov_vs_info_recall': pearson(ecov, ir),
            'facts_total': sum(r['facts_total'] for r in rows),
            'facts_missing': sum(r['facts_missing'] for r in rows),
            'rows': rows,
        }
        print(f"== {arm}: n={len(rows)} coverage_mean={out[arm]['coverage_mean']:.4f} "
              f"score_mean={out[arm]['score_mean']:.4f}")
        for key in ('r_coverage_vs_total', 'r_coverage_vs_info_recall',
                    'r_value_cov_vs_info_recall', 'r_entity_cov_vs_info_recall'):
            r, t, n = out[arm][key]
            label = 'n/a' if r is None else f"r={r:+.4f} t={t:+.2f}"
            print(f"   {key:32s} {label} (n={n})")
        print(f"   facts_total={out[arm]['facts_total']} "
              f"missing={out[arm]['facts_missing']} "
              f"({out[arm]['facts_missing'] / max(1, out[arm]['facts_total']):.1%})")

    dest = '<HOST_WORKSPACE>/_analysis/assertion_validate.json'
    with open(dest, 'w', encoding='utf-8') as handle:
        json.dump(out, handle, ensure_ascii=False, indent=2)
    print('wrote', dest)


if __name__ == '__main__':
    main()
