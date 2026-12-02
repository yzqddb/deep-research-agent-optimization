"""Does the agent's own checklist contain the names the rubric asks for?

This is the feasibility gate for any closed-loop coverage intervention: a
verifier can only chase names the plan already mentions.  For every task we
look up the exact quoted spans of its rubric criteria inside the task's
``checklist.yaml`` and report the hit rate, per arm (baseline vs R1).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enum_probe as ep  # noqa: E402

REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RUNS = os.path.join(REPO, 'eval/dr_bench/results')
WS_RE = re.compile(r'\s+')


def key(text: str) -> str:
    return ep.norm(text).strip(" .,;:()[]{}\"'*_|-")


def load_checklist(work: str) -> str:
    path = os.path.join(work, 'checklist.yaml')
    if not os.path.isfile(path):
        return ''
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as handle:
            return key(handle.read())
    except OSError:
        return ''


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', nargs='+', required=True,
                    help='name=path pairs, e.g. baseline=%s' % os.path.join(RUNS, 'runs_baseline/ms_deepresearch_v2_baseline'))
    ap.add_argument('--json')
    args = ap.parse_args()

    tasks = ep.load_tasks()
    by_id = {}
    for idx, obj in tasks.items():
        tid = str(obj.get('id'))
        if tid:
            by_id[tid] = idx

    summary = {}
    per_task_store = {}
    for spec in args.runs:
        name, _, root = spec.partition('=')
        rows = []
        for tid in sorted(os.listdir(root)) if os.path.isdir(root) else []:
            work = os.path.join(root, tid)
            if not os.path.isdir(work):
                continue
            idx = by_id.get(tid)
            if idx is None:
                continue
            checklist = load_checklist(work)
            if not checklist:
                continue
            total = found = 0
            dim_hits = {}
            for dim, items in ((tasks[idx].get('content') or {}).get('rubric') or {}).items():
                d_tot = d_hit = 0
                for criterion in items:
                    for span in ep.quoted_spans(criterion):
                        s = key(span)
                        if len(s) < 3:
                            continue
                        d_tot += 1
                        if s in checklist:
                            d_hit += 1
                dim_hits[dim] = (d_hit, d_tot)
                total += d_tot
                found += d_hit
            rows.append((tid, idx, found, total, dim_hits))
            per_task_store[f'{name}:{tid}'] = {'idx': idx, 'found': found, 'total': total}
        tot = sum(r[3] for r in rows)
        hit = sum(r[2] for r in rows)
        print(f'== {name}: {len(rows)} tasks with checklist, {hit}/{tot} rubric spans present '
              f'in the agent checklist = {hit / tot if tot else 0:.3f}')
        for dim in ('info_recall', 'analysis', 'presentation'):
            d_h = sum(r[4].get(dim, (0, 0))[0] for r in rows)
            d_t = sum(r[4].get(dim, (0, 0))[1] for r in rows)
            print(f'   {dim:>13} {d_h:5d}/{d_t:<5d} = {d_h / d_t if d_t else 0:.3f}')
        worst = sorted(rows, key=lambda r: (r[2] / r[3]) if r[3] else 9)[:5]
        best = sorted(rows, key=lambda r: -(r[2] / r[3]) if r[3] else 9)[:5]
        print('   weakest: ' + ', '.join(f'{t} {h}/{n}={h / n:.2f}' for t, _, h, n, _ in worst if n))
        print('   strongest: ' + ', '.join(f'{t} {h}/{n}={h / n:.2f}' for t, _, h, n, _ in best if n))
        summary[name] = {'tasks': len(rows), 'spans': tot, 'found': hit,
                         'rate': (hit / tot) if tot else None}

    keys = [k for k in per_task_store if k.startswith('baseline:')]
    if keys:
        print('\n== per-task (baseline vs later arm, only shared tasks)')
        later = [n for n in summary if n != 'baseline']
        for k in sorted(keys, key=lambda k: per_task_store[k]['idx']):
            tid = k.split(':', 1)[1]
            base = per_task_store[k]
            line = f'  idx {base["idx"]:>3} {tid:<10} baseline {base["found"]:>3}/{base["total"]:<3}'
            for n in later:
                other = per_task_store.get(f'{n}:{tid}')
                if other:
                    line += f' | {n} {other["found"]:>3}/{other["total"]:<3}'
            print(line)

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as handle:
            json.dump({'summary': summary, 'per_task': per_task_store}, handle,
                      ensure_ascii=False, indent=1)
        print(f'\nwrote {args.json}')


if __name__ == '__main__':
    main()
