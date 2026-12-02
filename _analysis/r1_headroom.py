#!/usr/bin/env python3
"""Headroom of the "write what you already have" intervention family.

R1 (exhaustive assertion protocol) can only recover rubric items whose content
is *already in the evidence notes*.  Items that are in neither the report nor
the notes would need new retrieval, which R1 does not do.

For every quoted rubric span we therefore classify:
    in_report        already asserted        -> no headroom
    notes_only       in notes, not in report -> ADDRESSABLE by R1
    nowhere          in neither              -> needs new retrieval

Usage: python r1_headroom.py [--idx 1,2,3] [--limit N]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from enum_probe import _QUOTE_RE, norm, load_tasks  # noqa: E402

BENCH = '<HOST_WORKSPACE>/DeepResearch Bench II/DeepResearch-Bench-II'
REPO = '<HOST_WORKSPACE>/ms-agent/ms-agent'
RUNS = os.path.join(REPO, 'eval/dr_bench/results/runs_baseline/ms_deepresearch_v2_baseline')
DIMS = ('info_recall', 'analysis', 'presentation')


def load_notes_text(task_id: str) -> str:
    notes_dir = os.path.join(RUNS, task_id, 'evidence', 'notes')
    if not os.path.isdir(notes_dir):
        return ''
    chunks = []
    for name in sorted(os.listdir(notes_dir)):
        if not name.endswith('.md'):
            continue
        try:
            with open(os.path.join(notes_dir, name), encoding='utf-8', errors='replace') as fh:
                chunks.append(fh.read())
        except OSError:
            pass
    return '\n'.join(chunks)


def load_report_text(task_id: str) -> str:
    base = os.path.join(RUNS, task_id)
    for rel in ('reports/report.md', 'final_report.md'):
        path = os.path.join(base, rel)
        if os.path.isfile(path):
            with open(path, encoding='utf-8', errors='replace') as fh:
                return fh.read()
    return ''


_STOP = {'e.g', 'i.e', 'etc', 'vs'}


def spans_of(criteria):
    """Normalized quoted spans of a list of rubric criteria (order preserved)."""
    out = []
    for crit in criteria:
        for m in _QUOTE_RE.finditer(crit or ''):
            span = norm(m.group(1)).strip(' .,;:')
            if len(span) < 3 or span in _STOP or span in out:
                continue
            out.append(span)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--idx', default='')
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()

    want = {int(x) for x in args.idx.split(',') if x.strip()} if args.idx else None

    tasks = load_tasks()
    order = sorted(tasks.keys())
    if args.limit:
        order = order[:args.limit]

    tot = {'spans': 0, 'in_report': 0, 'notes_only': 0, 'nowhere': 0, 'no_notes': 0}
    per_dim = {d: dict(tot) for d in DIMS}
    detail = {}
    for idx in order:
        task = tasks[idx]
        tid = task.get('id')
        if not tid:
            continue
        report = norm(load_report_text(tid))
        notes = norm(load_notes_text(tid))
        if not notes:
            tot['no_notes'] += 1
        row = dict(tot)
        row['spans'] = 0
        row['in_report'] = row['notes_only'] = row['nowhere'] = 0
        row['no_notes'] = 0
        per_dim_row = {d: {'spans': 0, 'in_report': 0, 'notes_only': 0, 'nowhere': 0} for d in DIMS}
        rubric = (task.get('content') or {}).get('rubric') or {}
        for dim in DIMS:
            for span in spans_of(rubric.get(dim, [])):
                cand = per_dim_row[dim]
                cand['spans'] += 1
                row['spans'] += 1
                if span in report:
                    cand['in_report'] += 1
                    row['in_report'] += 1
                elif notes and span in notes:
                    cand['notes_only'] += 1
                    row['notes_only'] += 1
                else:
                    cand['nowhere'] += 1
                    row['nowhere'] += 1
        for key in ('spans', 'in_report', 'notes_only', 'nowhere'):
            tot[key] += row[key]
        for dim in DIMS:
            for key in ('spans', 'in_report', 'notes_only', 'nowhere'):
                per_dim[dim][key] += per_dim_row[dim][key]
        detail[idx] = {'task_id': tid, **row, 'dims': per_dim_row}
        if want and idx in want:
            print(f"idx {idx:>3} {tid:<10} spans {row['spans']:>4}  "
                  f"in_report {row['in_report']:>4}  notes_only {row['notes_only']:>4}  "
                  f"nowhere {row['nowhere']:>4}")

    n = len([i for i in order if i in detail])
    print(f"\n== headroom over {n} tasks (baseline) ==")
    for label, d in [('ALL', tot)] + [(k, per_dim[k]) for k in DIMS]:
        s = d['spans'] or 1
        print(f"{label:>13}  spans {d['spans']:>5}  "
              f"in_report {d['in_report']:>5} ({d['in_report']/s:6.1%})  "
              f"notes_only {d['notes_only']:>5} ({d['notes_only']/s:6.1%})  "
              f"nowhere {d['nowhere']:>5} ({d['nowhere']/s:6.1%})")
    print(f"tasks without notes: {tot['no_notes']}")
    if want:
        for idx in sorted(want):
            if idx in detail:
                d = detail[idx]
                print(f"\nidx {idx} ({d['task_id']})")
                for dim in DIMS:
                    c = d['dims'][dim]
                    if c['spans']:
                        print(f"   {dim:>13} spans {c['spans']:>4} in_report {c['in_report']:>4} "
                              f"notes_only {c['notes_only']:>4} nowhere {c['nowhere']:>4}")
    with open(os.path.join(HERE, 'r1_headroom.json'), 'w', encoding='utf-8') as fh:
        json.dump({'total': tot, 'per_dim': per_dim, 'per_task': detail}, fh,
                  ensure_ascii=False, indent=1)
    print(f"\nwrote {os.path.join(HERE, 'r1_headroom.json')}")


if __name__ == '__main__':
    main()
