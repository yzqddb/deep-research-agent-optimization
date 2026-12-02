#!/usr/bin/env python3
"""Quoted-entity recall probe for DeepResearch Bench II.

Why this metric and not the df-token proxy:
    The df<=5-token proxy (`proxy_metric.py`) correlated only r=+0.20 with the
    judge score, because most rubric criteria are qualitative and their rare
    tokens are incidental.  But the *enumeration* criteria are different in
    kind: DRB-II literally quotes the required item
    ("Correctly list India's program: 'Rashtriya Swasthya Bima Yojana'").
    Those quoted spans are exactly the atoms the judge checks for, so
    "fraction of rubric-quoted spans present in the report" is a
    high-fidelity, judge-free readout for the failure mode R1 targets.

Usage:
    python enum_probe.py REPORT_DIR_A [REPORT_DIR_B ...]
    python enum_probe.py --raw RAW_A.jsonl [--raw RAW_B.jsonl]
    python enum_probe.py --idx 1,2,3 REPORT_DIR [REPORT_DIR_B]

A "REPORT_DIR" is a directory holding idx-<N>.md files (the same layout
run_evaluation.py consumes).  Pass several to get a side-by-side table.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Sequence, Tuple

BENCH = ('<HOST_WORKSPACE>/'
         'DeepResearch Bench II/DeepResearch-Bench-II')
TASKS = os.path.join(BENCH, 'tasks_and_rubrics.jsonl')
DIMS = ('info_recall', 'analysis', 'presentation')

# Straight/curly/CJK quotes.  We deliberately do NOT match bare capitalized
# phrases: proper-noun guessing produced false positives in earlier probes
# (see the `[14]` / `2014` lesson), whereas a quoted span is an explicit
# instruction from the rubric author.
_QUOTE_RE = re.compile(
    r'[A-Za-z]*[\'"\u2018\u2019\u201c\u201d\u300c\u300d\u300e\u300f]'
    r'([^\'"\u2018\u2019\u201c\u201d\u300c\u300d\u300e\u300f]{3,90})'
    r'[\'"\u2018\u2019\u201c\u201d\u300c\u300d\u300e\u300f]')

_WS_RE = re.compile(r'\s+')
# Reports are markdown; strip link targets and inline code fences so a URL
# containing the entity name does not count as an assertion.
_LINK_RE = re.compile(r'\((?:https?://|mailto:)[^)]*\)')
_URL_RE = re.compile(r'https?://\S+')


def norm(text: str) -> str:
    text = _LINK_RE.sub(' ', text or '')
    text = _URL_RE.sub(' ', text)
    text = text.replace('\u2019', "'").replace('\u2018', "'")
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = _WS_RE.sub(' ', text)
    return text.lower()


def quoted_spans(criterion: str) -> List[str]:
    out: List[str] = []
    for raw in _QUOTE_RE.findall(criterion or ''):
        span = _WS_RE.sub(' ', raw).strip(' .,;:')
        if len(span) < 3:
            continue
        if span.lower() in {'e.g', 'i.e', 'etc', 'vs'}:
            continue
        if span not in out:
            out.append(span)
    return out


def load_tasks(path: str = TASKS) -> Dict[int, dict]:
    tasks: Dict[int, dict] = {}
    with open(path, 'r', encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            tasks[int(obj['idx'])] = obj
    return tasks


def load_reports(report_dir: str) -> Dict[int, str]:
    out: Dict[int, str] = {}
    if not os.path.isdir(report_dir):
        return out
    for name in sorted(os.listdir(report_dir)):
        match = re.match(r'^idx-(\d+)(?:\..+)?$', name)
        if not match:
            continue
        path = os.path.join(report_dir, name)
        try:
            with open(path, 'r', encoding='utf-8', errors='replace') as handle:
                out[int(match.group(1))] = handle.read()
        except OSError:
            continue
    return out


def load_raw(path: str) -> Dict[int, str]:
    """Map idx -> article for a dr_bench_runner raw jsonl (ids are task ids)."""
    tasks = load_tasks()
    by_id = {str(o.get('id')): int(o['idx']) for o in tasks.values()}
    out: Dict[int, str] = {}
    with open(path, 'r', encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = by_id.get(str(obj.get('id')))
            if idx is None:
                continue
            out[idx] = obj.get('article') or ''
    return out


def probe(reports: Dict[int, str], tasks: Dict[int, dict],
          only: Optional[Sequence[int]] = None,
          include_non_quoted: bool = True) -> dict:
    """Return {idx: {dim: {...}}, 'TOTAL': {...}} of quoted-span recall."""
    per_idx: Dict[int, dict] = {}
    agg: Dict[str, dict] = {d: {'spans': 0, 'present': 0, 'crit': 0}
                            for d in DIMS}
    for idx, task in sorted(tasks.items()):
        if only is not None and idx not in only:
            continue
        text = reports.get(idx)
        if text is None:
            continue
        body = norm(text)
        row: Dict[str, dict] = {}
        for dim in DIMS:
            criteria = (task.get('content') or {}).get('rubric', {}).get(dim) or []
            n_spans = n_present = n_crit = 0
            missing: List[str] = []
            for criterion in criteria:
                spans = quoted_spans(criterion)
                if not spans:
                    continue
                n_crit += 1
                hits = 0
                for span in spans:
                    n_spans += 1
                    if norm(span) in body:
                        n_present += 1
                        hits += 1
                    else:
                        missing.append(span)
                if include_non_quoted:
                    # A criterion counts as satisfied only when every one of
                    # its quoted atoms appears.
                    pass
                _ = hits
            row[dim] = {
                'criteria_with_quotes': n_crit,
                'spans': n_spans,
                'present': n_present,
                'recall': (n_present / n_spans) if n_spans else None,
                'missing': missing[:40],
            }
            agg[dim]['spans'] += n_spans
            agg[dim]['present'] += n_present
            agg[dim]['crit'] += n_crit
        if n_any := any(row[d]['spans'] for d in DIMS):
            per_idx[idx] = row
            _ = n_any
    total = {d: {
        'criteria_with_quotes': agg[d]['crit'],
        'spans': agg[d]['spans'],
        'present': agg[d]['present'],
        'recall': (agg[d]['present'] / agg[d]['spans'])
        if agg[d]['spans'] else None,
    } for d in DIMS}
    spans = sum(agg[d]['spans'] for d in DIMS)
    present = sum(agg[d]['present'] for d in DIMS)
    total['ALL'] = {
        'criteria_with_quotes': sum(agg[d]['crit'] for d in DIMS),
        'spans': spans,
        'present': present,
        'recall': (present / spans) if spans else None,
    }
    return {'per_idx': per_idx, 'total': total}


def fmt(value: Optional[float]) -> str:
    return '  n/a ' if value is None else f'{value:6.3f}'


def load_judge(path: str) -> Dict[int, dict]:
    """Map idx -> {'total': rate, 'info_recall': rate, ...} from a judge jsonl."""
    out: Dict[int, dict] = {}
    with open(path, 'r', encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            scores = ((obj.get('result') or {}).get('scores') or {})
            if not scores:
                continue
            row: Dict[str, float] = {}
            hits = total = 0
            for dim, items in scores.items():
                if not isinstance(items, dict) or not items:
                    continue
                ones = sum(1 for entry in items.values()
                           if (entry or {}).get('score') == 1)
                row[dim] = ones / len(items)
                hits += ones
                total += len(items)
            row['total'] = (hits / total) if total else 0.0
            out[int(obj['idx'])] = row
    return out


def pearson(xs: Sequence[float], ys: Sequence[float]) -> Tuple[float, float]:
    n = len(xs)
    if n < 3:
        return 0.0, 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return 0.0, 0.0
    r = sxy / (sxx ** 0.5 * syy ** 0.5)
    t = r * ((n - 2) / max(1e-12, 1 - r * r)) ** 0.5
    return r, t


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('report_dirs', nargs='*', help='dirs of idx-<N>.md')
    ap.add_argument('--raw', action='append', default=[],
                    help='dr_bench_runner raw jsonl (repeatable)')
    ap.add_argument('--idx', default='', help='comma-separated idx filter')
    ap.add_argument('--json', default='', help='write full result here')
    ap.add_argument('--corr', action='append', default=[],
                    help='ARM_BASENAME=judge.jsonl; correlate per-task recall '
                         'with the judged per-task total')
    ap.add_argument('--top', type=int, default=12,
                    help='how many missing spans to print per arm')
    args = ap.parse_args(argv)

    only = None
    if args.idx.strip():
        only = [int(x) for x in args.idx.split(',') if x.strip()]

    tasks = load_tasks()
    arms: List[Tuple[str, Dict[int, str]]] = []
    for report_dir in args.report_dirs:
        arms.append((os.path.basename(report_dir.rstrip('/')),
                     load_reports(report_dir)))
    for raw in args.raw:
        arms.append((os.path.basename(raw), load_raw(raw)))

    if not arms:
        ap.error('give at least one report dir or --raw')

    results = {}
    for name, reports in arms:
        res = probe(reports, tasks, only)
        results[name] = res
        print(f'== {name}: {len(res["per_idx"])} tasks with rubric quotes')
        print(f'{"dim":>13} {"crit":>5} {"spans":>6} {"hit":>6} {"recall":>7}')
        for dim in DIMS + ('ALL',):
            row = res['total'][dim]
            print(f'{dim:>13} {row["criteria_with_quotes"]:>5} '
                  f'{row["spans"]:>6} {row["present"]:>6} '
                  f'{fmt(row["recall"])}')
        print()

    if len(arms) > 1:
        base = results[arms[0][0]]['per_idx']
        for name, _ in arms[1:]:
            cand = results[name]['per_idx']
            shared = sorted(set(base) & set(cand))
            print(f'== delta {arms[0][0]} -> {name} (n={len(shared)} tasks)')
            for dim in DIMS + ('ALL',):
                dims = DIMS if dim == 'ALL' else (dim,)

                def _sum(src, i, d):
                    return (src[i][d]['present'], src[i][d]['spans'])

                b = n = c = m = 0
                for i in shared:
                    for d in dims:
                        if d in base[i]:
                            pb, sb = _sum(base, i, d)
                            b += pb
                            n += sb
                        if d in cand[i]:
                            pc, sc = _sum(cand, i, d)
                            c += pc
                            m += sc
                br = (b / n) if n else None
                cr = (c / m) if m else None
                if br is None or cr is None:
                    print(f'{dim:>13} base {fmt(br)}  cand {fmt(cr)}')
                else:
                    print(f'{dim:>13} base {fmt(br)}  cand {fmt(cr)}  '
                          f'{cr - br:+.3f}')
            print()
            for idx in shared[:6]:
                row_b, row_c = base[idx], cand[idx]
                nb, nc = [], []
                for dim in DIMS:
                    nb += row_b[dim]['missing']
                    nc += row_c[dim]['missing']
                print(f'  idx {idx}: missing spans {len(nb)} -> {len(nc)}')
                if args.top:
                    for span in nc[:args.top]:
                        print(f'      still missing: {span[:88]}')

    if args.corr:
        print('== quoted-span recall vs judge (per-task pearson)')
        for spec in args.corr:
            if '=' in spec:
                arm_name, judge_path = spec.split('=', 1)
            else:
                arm_name, judge_path = arms[0][0], spec
            res = results.get(arm_name)
            if res is None:
                print(f'  {arm_name}: no such arm (have {list(results)})')
                continue
            judge = load_judge(judge_path)
            xs_all: List[float] = []
            ys_all: List[float] = []
            xs_dim: Dict[str, List[float]] = {d: [] for d in DIMS}
            ys_dim: Dict[str, List[float]] = {d: [] for d in DIMS}
            for idx, row in res['per_idx'].items():
                jrow = judge.get(idx)
                if not jrow:
                    continue
                spans = sum(row[d]['spans'] for d in DIMS)
                if not spans:
                    continue
                xs_all.append(sum(row[d]['present'] for d in DIMS) / spans)
                ys_all.append(jrow['total'])
                for d in DIMS:
                    if row[d]['spans'] and d in jrow:
                        xs_dim[d].append(row[d]['present'] / row[d]['spans'])
                        ys_dim[d].append(jrow[d])
            if len(xs_all) < 3:
                print(f'  {arm_name}: only {len(xs_all)} paired tasks')
                continue
            r, t = pearson(xs_all, ys_all)
            print(f'  {arm_name:>34} n={len(xs_all):>3}  '
                  f'r(recall,total)={r:+.4f} (t={t:+.2f})')
            for d in DIMS:
                if len(xs_dim[d]) >= 3:
                    rd, td = pearson(xs_dim[d], ys_dim[d])
                    print(f'      {d:>13} n={len(xs_dim[d]):>3}  '
                          f'r={rd:+.4f} (t={td:+.2f})')
        print()

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as handle:
            json.dump(results, handle, ensure_ascii=False, indent=1)
        print(f'wrote {args.json}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
