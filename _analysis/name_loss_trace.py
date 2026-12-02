"""Strict, name-level trace of where a required entity is lost.

The rare-token trace (`nowhere_trace.py`) is too loose: citation markers and
bare years make a "discriminating token" look present when the entity the judge
asks for is not there at all.  The quoted-span probe (`enum_probe.py`) is
strict but only looks at the report.  This script closes the loop: take the
rubric's quoted spans (the *exact* names the judge checks) and find the
outermost layer each one reaches.

    report        the exact span appears in the finished report
    notes_only    in an evidence note, but not in the report
    bodies_only   fetched into a page body, but never made it into a note
    absent        never fetched at all

`bodies_only` is the decisive bucket.  If it dominates, the loss is in the
searcher's read/persist step and a deterministic body-scanning tool fixes it;
if `absent` dominates, the loss is in query formulation and the fix has to be
per-item query generation instead.

Usage:
    python name_loss_trace.py [--runs DIR] [--judge JSONL] [--limit N]
                              [--json OUT] [--workers N]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Dict, Iterable, List, Optional, Set, Tuple

_ANALYSIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _ANALYSIS_DIR not in sys.path:
    sys.path.insert(0, _ANALYSIS_DIR)

from enum_probe import _QUOTE_RE, norm  # noqa: E402

WORKSPACE = os.path.dirname(_ANALYSIS_DIR)
BENCH = os.path.join(
    WORKSPACE, 'DeepResearch Bench II', 'DeepResearch-Bench-II')
TASKS = os.path.join(BENCH, 'tasks_and_rubrics.jsonl')
DEFAULT_RUNS = os.path.join(
    WORKSPACE, 'ms-agent', 'ms-agent', 'eval', 'dr_bench', 'results',
    'runs_baseline', 'ms_deepresearch_v2_baseline')

_WS_RE = re.compile(r'\s+')
_STRIP = ' .,;:()[]{}"\'`*_|'


def span_key(text: str) -> str:
    """Normalise a quoted span for exact-name matching."""
    key = norm(text).strip(_STRIP)
    return _WS_RE.sub(' ', key)


def spans_of(criterion: str) -> List[str]:
    out: List[str] = []
    for raw in _QUOTE_RE.findall(criterion or ''):
        span = _WS_RE.sub(' ', raw).strip(_STRIP)
        if len(span) < 3 or span.lower() in {'e.g', 'i.e', 'etc', 'vs'}:
            continue
        if span not in out:
            out.append(span)
    return out


def load_tasks(path: str = TASKS) -> Dict[int, dict]:
    """idx -> {'id': task_id, 'rubric': {dim: [criterion, ...]}}."""
    tasks: Dict[int, dict] = {}
    with open(path, 'r', encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = obj.get('idx')
            if idx is None:
                continue
            content = obj.get('content') or {}
            rubric = content.get('rubric') or {}
            tasks[int(idx)] = {
                'id': obj.get('id') or obj.get('task_id') or '',
                'rubric': rubric,
            }
    return tasks


def flat(path: str) -> str:
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as handle:
            return _WS_RE.sub(' ', norm(handle.read()))
    except OSError:
        return ''


def concat_md(paths: Iterable[str]) -> str:
    return ' '.join(flat(p) for p in paths)


def workdir_bodies(work: str) -> List[str]:
    """All fetched page bodies the searcher could have read."""
    found: List[str] = []
    root = os.path.join(work, '.ms_agent', 'web_search')
    if not os.path.isdir(root):
        root = work
    for base, dirs, files in os.walk(root):
        for name in files:
            if name.endswith('.md') and (
                    os.sep + 'bodies' + os.sep in base + os.sep
                    or name.startswith('search_result_')):
                found.append(os.path.join(base, name))
    return found


def trace_task(args: Tuple[int, str, str, List[str]]) -> dict:
    """Classify every quoted span of one task by the outermost layer it reaches."""
    idx, task_id, work, spans = args
    pairs: List[Tuple[str, str]] = []
    seen: Set[str] = set()
    for span in spans:
        key = span_key(span)
        if key and key not in seen:
            seen.add(key)
            pairs.append((key, span))
    keys = [key for key, _ in pairs]

    # Match the benchmark runner's own locator (_find_report_md in
    # projects/deep_research/v2/eval/dr_bench_runner.py): it reads the
    # top-level final_report.md first, and reports/report.md is NOT in its
    # candidate list (commented out there). Anything else measures a file
    # the judge never saw.
    report_paths = [
        os.path.join(work, 'final_report.md'),
        os.path.join(work, 'reports', 'report.md'),
    ]
    report_text = ''
    for path in report_paths:
        report_text = flat(path)
        if report_text:
            break

    notes_dir = os.path.join(work, 'evidence', 'notes')
    note_paths: List[str] = []
    if os.path.isdir(notes_dir):
        note_paths = [
            os.path.join(notes_dir, n) for n in sorted(os.listdir(notes_dir))
            if n.endswith('.md')
        ]
    notes_text = concat_md(note_paths)

    body_paths = workdir_bodies(work)

    layers = {'report': 0, 'notes_only': 0, 'bodies_only': 0, 'absent': 0}
    missing: List[dict] = []
    for key, span in pairs:
        if key in report_text:
            layers['report'] += 1
            continue
        if key in notes_text:
            layers['notes_only'] += 1
            missing.append({'span': span, 'layer': 'notes_only'})
            continue
        in_body = False
        for path in body_paths:
            if key in flat(path):
                in_body = True
                break
        if in_body:
            layers['bodies_only'] += 1
        else:
            layers['absent'] += 1
        missing.append({'span': span, 'layer': 'bodies_only' if in_body else 'absent'})

    return {
        'idx': idx,
        'task_id': task_id,
        'spans': len(keys),
        'notes': len(note_paths),
        'bodies': len(body_paths),
        'layers': layers,
        'missing': missing,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--runs', default=DEFAULT_RUNS)
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--min-idx', type=int, default=0)
    parser.add_argument('--json', default=os.path.join(_ANALYSIS_DIR, 'name_loss_trace.json'))
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--keep-incomplete', action='store_true',
                        help='also trace task dirs whose report does not exist yet (default: skip '
                             'them -- an unfinished round otherwise reads as "all spans absent")')
    args = parser.parse_args()

    tasks = load_tasks()
    ids = {}
    for idx, task in tasks.items():
        if task['id']:
            ids[task['id']] = idx

    todo: List[Tuple[int, str, str, List[str]]] = []
    in_flight: List[str] = []
    for name in sorted(os.listdir(args.runs)):
        work = os.path.join(args.runs, name)
        if not os.path.isdir(work) or name not in ids:
            continue
        idx = ids[name]
        if idx < args.min_idx:
            continue
        # A round in progress leaves task dirs behind without a report. Counting
        # those as "every span absent" silently reports a catastrophe that is
        # just unfinished work -- it flipped the sign of an arm comparison once.
        if not args.keep_incomplete:
            has_report = any(
                os.path.exists(p) and os.path.getsize(p) > 0
                for p in (os.path.join(work, 'final_report.md'),
                          os.path.join(work, 'reports', 'report.md'))
            )
            if not has_report:
                in_flight.append(f'{idx}:{name}')
                continue
        spans: List[str] = []
        for criteria in tasks[idx]['rubric'].values():
            for criterion in criteria:
                spans.extend(spans_of(criterion))
        if not spans:
            continue
        todo.append((idx, name, work, spans))
    todo.sort()
    if args.limit:
        todo = todo[:args.limit]
    if in_flight:
        print(f'skipped {len(in_flight)} task(s) with no report yet '
              f'(unfinished round): {", ".join(in_flight[:12])}'
              f'{" ..." if len(in_flight) > 12 else ""}', flush=True)

    print(f'tracing {len(todo)} tasks with {args.workers} workers ...', flush=True)
    totals = {'report': 0, 'notes_only': 0, 'bodies_only': 0, 'absent': 0}
    spans_total = 0
    per_task: List[dict] = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(trace_task, item): item for item in todo}
        for done, future in enumerate(as_completed(futures), start=1):
            try:
                row = future.result()
            except Exception as exc:  # noqa: BLE001
                item = futures[future]
                print(f'  !! idx={item[0]} failed: {exc}', flush=True)
                continue
            per_task.append(row)
            spans_total += row['spans']
            for key, value in row['layers'].items():
                totals[key] += value
            if done % 10 == 0 or done == len(todo):
                print(f'  {done}/{len(todo)} done, spans={spans_total}', flush=True)

    per_task.sort(key=lambda r: r['idx'])
    print(f'\n== name-level loss trace over {len(per_task)} tasks / '
          f'{spans_total} quoted spans ==')
    for key in ('report', 'notes_only', 'bodies_only', 'absent'):
        value = totals[key]
        share = value / spans_total if spans_total else 0.0
        print(f'  {key:12s} {value:6d}  {share:6.2%}')

    hidden = totals['notes_only'] + totals['bodies_only']
    print(f'\n  writing-side addressable (notes_only) = {totals["notes_only"]} '
          f'({totals["notes_only"] / spans_total:.2%})' if spans_total else '')
    print(f'  retrieval-side addressable (notes_only+bodies_only) = {hidden} '
          f'({hidden / spans_total:.2%})' if spans_total else '')
    print(f'  never fetched (absent) = {totals["absent"]} '
          f'({totals["absent"] / spans_total:.2%})' if spans_total else '')

    payload = {
        'runs': args.runs,
        'tasks': len(per_task),
        'spans_total': spans_total,
        'totals': totals,
        'per_task': per_task,
    }
    with open(args.json, 'w', encoding='utf-8') as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=1)
    print(f'\nwrote {args.json}')


if __name__ == '__main__':
    main()
