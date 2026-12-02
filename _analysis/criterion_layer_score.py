#!/usr/bin/env python3
"""criterion_layer_score.py -- join the two things we have been measuring separately.

`name_loss_trace.py` classifies every quoted span of a task's rubric by the outermost layer it
reaches (report / notes_only / bodies_only / absent).  The judge, separately, gives a score in
{-1, 0, 1} per *criterion*.  This instrument joins them at the criterion level and asks the one
question that decides where to spend the next intervention:

    among rubric criteria whose expected spans ARE in the report, how many still score 0?

If that number is high, delivering evidence is not the binding constraint and the writer's
assertion behaviour is; if it is low, coverage is the constraint and retrieval is worth more work.
The complementary cell (criteria that score 1 while their spans are absent) prices ungrounded
credit at criterion granularity.

Usage:
  criterion_layer_score.py --runs <run_dir> --result <result_*.jsonl> \\
      [--trace-json out.json] [--tasks tasks_and_rubrics.jsonl] [--limit N] [--workers W]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from multiprocessing import Pool
from typing import Dict, List, Optional, Tuple

_ANALYSIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _ANALYSIS_DIR not in sys.path:
    sys.path.insert(0, _ANALYSIS_DIR)

from name_loss_trace import (  # noqa: E402  (path set up above)
    BENCH, DEFAULT_RUNS, TASKS, concat_md, flat, load_tasks, span_key, spans_of, workdir_bodies,
)

LAYERS = ('report', 'notes_only', 'bodies_only', 'absent')
_RANK = {name: i for i, name in enumerate(LAYERS)}


def load_result(path: str) -> Dict[int, dict]:
    """idx -> {dim: {criterion: {'score': int, ...}}} skipping error rows.

    Judge rows are shaped {'model', 'idx', 'result': {'task', 'scores', ...}}:
    the scores live one level down, and a batch that failed after its retries
    carries its error inside 'result' instead.  Reading `obj['scores']` (which
    does not exist) silently yields zero rows rather than an exception.
    """
    out: Dict[int, dict] = {}
    with open(path, 'r', encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            res = obj.get('result')
            if not isinstance(res, dict) or res.get('error'):
                continue
            idx = obj.get('idx')
            if idx is None:
                continue
            out[int(idx)] = res.get('scores') or {}
    return out


def classify(work: str, pairs: List[Tuple[str, str]]) -> Dict[str, str]:
    """span key -> outermost layer reached (see name_loss_trace.trace_task for the rationale)."""
    report_text = ''
    for path in (os.path.join(work, 'final_report.md'), os.path.join(work, 'reports', 'report.md')):
        report_text = flat(path)
        if report_text:
            break
    notes_dir = os.path.join(work, 'evidence', 'notes')
    note_paths = []
    if os.path.isdir(notes_dir):
        note_paths = [os.path.join(notes_dir, n) for n in sorted(os.listdir(notes_dir))
                      if n.endswith('.md')]
    notes_text = concat_md(note_paths)
    body_paths = workdir_bodies(work)
    bodies = [flat(p) for p in body_paths]

    out: Dict[str, str] = {}
    for key, _span in pairs:
        if key in report_text:
            out[key] = 'report'
        elif key in notes_text:
            out[key] = 'notes_only'
        elif any(key in text for text in bodies):
            out[key] = 'bodies_only'
        else:
            out[key] = 'absent'
    return out


def work(job: Tuple[int, str, str, dict, dict]) -> List[dict]:
    """One task -> one row per criterion that carries at least one quoted span."""
    idx, task_id, workdir, rubric, scores = job
    if not workdir or not os.path.isdir(workdir):
        return []
    # collect the spans of every criterion first, so the run tree is read once per task
    per_dim: Dict[str, List[Tuple[str, List[str]]]] = {}
    pairs, seen = [], set()
    for dim, criteria in (rubric or {}).items():
        rows = []
        for crit in criteria or []:
            spans = [s for s in spans_of(crit) if span_key(s)]
            rows.append((crit, spans))
            for span in spans:
                key = span_key(span)
                if key not in seen:
                    seen.add(key)
                    pairs.append((key, span))
        per_dim[dim] = rows
    if not pairs:
        return []
    layer_of = classify(workdir, pairs)

    rows: List[dict] = []
    for dim, criteria in per_dim.items():
        cells = (scores or {}).get(dim) or {}
        for crit, spans in criteria:
            if not spans:
                continue
            layers = [layer_of.get(span_key(s), 'absent') for s in spans]
            best = min(layers, key=lambda name: _RANK[name])       # outermost layer reached
            worst = max(layers, key=lambda name: _RANK[name])
            cell = cells.get(crit) or {}
            score = cell.get('score')
            if score is None:
                continue
            rows.append({
                'idx': idx, 'task_id': task_id, 'dim': dim,
                'criterion': crit[:400], 'spans': spans[:6],
                'layer': best, 'worst_layer': worst, 'n_spans': len(spans),
                'min_span_len': min(len(s) for s in spans),
                'all_in_report': all(name == 'report' for name in layers),
                'any_absent': any(name == 'absent' for name in layers),
                'score': score, 'reason': (cell.get('reason') or '')[:400],
            })
    return rows


def summarise(rows: List[dict], label: str) -> dict:
    print(f'--- {label}')
    out = {}
    for dim in ('__all__', 'info_recall', 'analysis', 'presentation'):
        subset = rows if dim == '__all__' else [r for r in rows if r['dim'] == dim]
        if not subset:
            continue
        head = f'  {dim:<13} n={len(subset):<5} mean={sum(r["score"] for r in subset) / len(subset):+.4f}'
        print(head)
        stats = {}
        for layer in LAYERS:
            sel = [r for r in subset if r['layer'] == layer]
            if not sel:
                stats[layer] = {'n': 0}
                continue
            ones = sum(1 for r in sel if r['score'] == 1)
            zeros = sum(1 for r in sel if r['score'] == 0)
            neg = sum(1 for r in sel if r['score'] == -1)
            stats[layer] = {'n': len(sel), 'mean': sum(r['score'] for r in sel) / len(sel),
                            'scored1': ones, 'scored0': zeros, 'scored_neg': neg}
            print(f'      outermost={layer:<11} n={len(sel):<5} mean={stats[layer]["mean"]:+.4f}'
                  f'  1:{ones:<4} 0:{zeros:<4} -1:{neg}')
        # the decisive cell: expected span is delivered, and the criterion still scores 0
        delivered = [r for r in subset if r['layer'] == 'report']
        if delivered:
            z = sum(1 for r in delivered if r['score'] == 0)
            print(f'      >>> delivered-but-zero: {z}/{len(delivered)} = {z / len(delivered):.1%}'
                  f'  (evidence was in the report and the criterion still scored 0)')
            stats['delivered_but_zero'] = {'n': len(delivered), 'zero': z, 'share': z / len(delivered)}
        # the complementary cell: earns credit while no quoted span was ever retrieved
        ungrounded = [r for r in subset if r['layer'] == 'absent' and r['score'] == 1]
        stats['ungrounded_credit'] = {'n': len(ungrounded)}
        print(f'      >>> earned-but-never-retrieved: {len(ungrounded)}')
        out[dim] = stats
    # same split, but "all spans delivered" is a stricter delivered definition
    strict = [r for r in rows if r['all_in_report']]
    if strict:
        z = sum(1 for r in strict if r['score'] == 0)
        print(f'  strict(all spans in report): n={len(strict):<5} mean='
              f'{sum(r["score"] for r in strict) / len(strict):+.4f}  delivered-but-zero={z}/{len(strict)}')
        out['strict'] = {'n': len(strict), 'zero': z, 'mean': sum(r['score'] for r in strict) / len(strict)}
    # the clean version of that test: long, distinctive spans only, so an accidental substring
    # match (a bare year, a two-character term) cannot manufacture a "delivered" criterion
    for floor in (8, 12, 16):
        sel = [r for r in strict if r['min_span_len'] >= floor]
        if not sel:
            continue
        z = sum(1 for r in sel if r['score'] == 0)
        ones = sum(1 for r in sel if r['score'] == 1)
        print(f'  strict+longest-span>={floor:<3} n={len(sel):<5} mean='
              f'{sum(r["score"] for r in sel) / len(sel):+.4f}  1:{ones:<4} 0:{z}'
              f'  ({z / len(sel):.1%} zero)')
        out[f'strict_len{floor}'] = {'n': len(sel), 'zero': z, 'scored1': ones,
                                     'mean': sum(r['score'] for r in sel) / len(sel)}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default=DEFAULT_RUNS)
    ap.add_argument('--result', required=True)
    ap.add_argument('--tasks', default=TASKS)
    ap.add_argument('--label', default=None)
    ap.add_argument('--limit', type=int, default=None)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--json', default=None)
    args = ap.parse_args()

    tasks = load_tasks(args.tasks)
    scores = load_result(args.result)
    jobs = []
    for idx in sorted(set(tasks) & set(scores)):
        tid = str(tasks[idx].get('id') or '')
        jobs.append((idx, tid, os.path.join(args.runs, tid) if tid else '',
                     tasks[idx]['rubric'], scores[idx]))
    if args.limit:
        jobs = jobs[:args.limit]
    print(f'{len(jobs)} judged task(s) in {args.runs}')
    with Pool(args.workers) as pool:
        nested = pool.map(work, jobs)
    rows = [r for sub in nested for r in sub]
    label = args.label or args.runs
    summary = summarise(rows, f'{label} ({len({r["idx"] for r in rows})} tasks, {len(rows)} criteria)')

    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        with open(args.json, 'w', encoding='utf-8') as handle:
            json.dump({'runs': args.runs, 'result': args.result, 'rows': rows, 'summary': summary},
                      handle, ensure_ascii=False, indent=1)
        print(f'wrote {args.json}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
