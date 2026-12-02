#!/usr/bin/env python3
"""External gap: criteria that most other deep-research families state and we do not.

Why this exists
---------------
``_analysis/REPORT_TO_ADVISOR.md`` quotes three numbers from an "external
contrast" cell -- 182 criteria (4.7 %, worth +0.047) where "most other systems
got it and we did not", against a much smaller reverse count (asymmetry 3.6:1).
Those three numbers were quoted from a one-off shell computation and had **no
artifact**: ``grep`` over ``_analysis/*.py`` found no script that produces them,
so ``audit_summary_claims.py`` could only check that the *strings* appear in the
document.  That is not verification.

This script closes the loop.  It re-derives the cell from the shipped third-party
reports with exactly the same primitives as ``cross_family_spans.py``
(``norm`` from ``enum_probe``, ``spans_of`` from ``name_loss_trace``,
``load_dir`` from ``cross_family_spans``), so the numbers are reproducible from
artifacts on disk with zero model calls and zero API credits.

What it computes
----------------
For every rubric criterion that carries at least one quoted span, and every
third-party family that shipped a report for that task:

    k        how many of those families state >= 1 of the criterion's spans
    we       whether our own arm states >= 1 of them

Then, at thresholds K = 4..7:

    we_absent_others_present   not we and k >= K          (what we let fall)
    we_present_others_absent   we and k <= n_frameworks - K  (reverse)

Both are reported over the whole span-bearing universe and over the strict
subset where *all* families shipped the task (``n == n_frameworks``), so a
family's missing task cannot masquerade as a gap.

Usage
-----
  python3 _analysis/external_gap.py \
      --dataset "$BT/DRB2-dataset" --tasks "$BT/tasks_and_rubrics.jsonl" \
      --add-arm baseline="$BT/report_baseline/ms_deepresearch_v2_baseline" \
      --json _analysis/results/external_gap.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from enum_probe import norm                       # noqa: E402
from name_loss_trace import spans_of              # noqa: E402
from cross_family_spans import DIMS, load_dir      # noqa: E402

# Denominator of the layer map / advisor report: criteria carrying >= 1 span
# over the 132-task universe (== summary.crit_total of the ms-agent arms in
# _analysis/results/cross_family_spans.json).
TOTAL_CRITERIA = 3880


def load_tasks(path: str) -> Dict[int, dict]:
    tasks: Dict[int, dict] = {}
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = obj.get('idx')
            if idx is None:
                continue
            rubric = (obj.get('content') or {}).get('rubric') or {}
            if isinstance(rubric, str):
                try:
                    rubric = json.loads(rubric)
                except json.JSONDecodeError:
                    rubric = {}
            tasks[int(idx)] = {'id': obj.get('id') or '', 'rub': rubric}
    return tasks


def load_frameworks(root: str) -> List[Tuple[str, Dict[int, str]]]:
    out: List[Tuple[str, Dict[int, str]]] = []
    if not os.path.isdir(root):
        return out
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isdir(path):
            continue
        reports = load_dir(path)
        if reports:
            out.append((name, reports))
    return out


def collect(tasks: Dict[int, dict], frameworks: List[Tuple[str, Dict[int, str]]],
            our_reports: Dict[int, str]) -> List[dict]:
    """One record per criterion that carries >= 1 span (over tasks we shipped)."""
    cache: Dict[str, bool] = {}

    def has(text: str, span: str) -> bool:
        key = span
        needle = cache.get('#' + key)
        if needle is None:
            needle = norm(span)
            cache['#' + key] = needle
        return needle in text

    recs: List[dict] = []
    n_fw = len(frameworks)
    for idx in sorted(our_reports):
        task = tasks.get(idx)
        if not task:
            continue
        our_text = norm(our_reports[idx])
        fam = [(lab, norm(reports[idx])) for lab, reports in frameworks if idx in reports]
        for dim, criteria in (task.get('rub') or {}).items():
            if dim not in DIMS:
                continue
            for ci, crit in enumerate(criteria):
                spans = spans_of(crit)
                if not spans:
                    continue
                needles = [norm(s) for s in spans]
                we = any(n in our_text for n in needles)
                k = sum(1 for _lab, text in fam if any(n in text for n in needles))
                recs.append({'idx': idx, 'dim': dim, 'ci': ci, 'k': k,
                             'n': len(fam), 'n_fw': n_fw, 'we': we,
                             'spans': spans})
    return recs


def cells(recs: List[dict], K: int, strict: bool) -> dict:
    n_fw = recs[0]['n_fw'] if recs else 7
    sel = [r for r in recs if (not strict) or r['n'] == n_fw]
    a = [r for r in sel if (not r['we']) and r['k'] >= K]
    b = [r for r in sel if r['we'] and r['k'] <= r['n'] - K]
    return {'K': K, 'strict': strict, 'denominator': len(sel),
            'we_absent_others_present': len(a),
            'we_present_others_absent': len(b),
            'dims': {d: sum(1 for r in a if r['dim'] == d) for d in DIMS},
            'dims_rev': {d: sum(1 for r in b if r['dim'] == d) for d in DIMS}}


def show(res: dict) -> None:
    for c in res['cells']:
        tag = 'strict(all families shipped)' if c['strict'] else 'all available'
        print(f"--- K={c['K']}  [{tag}]  denominator={c['denominator']}")
        a, b = c['we_absent_others_present'], c['we_present_others_absent']
        print(f"    we miss, >= {c['K']} of others state it : {a:>5}"
              f"   ({a / TOTAL_CRITERIA:6.2%} of {TOTAL_CRITERIA}"
              f" = +{a / TOTAL_CRITERIA:.4f})"
              f"   dims {c['dims']}")
        print(f"    we state, <= {7 - c['K']} of others do   : {b:>5}"
              f"   ({b / TOTAL_CRITERIA:6.2%} of {TOTAL_CRITERIA})"
              f"   dims {c.get('dims_rev')}"
              f"   asymmetry {a / b if b else float('inf'):.2f}:1")


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', default='DRB2-dataset')
    ap.add_argument('--tasks', default='tasks_and_rubrics.jsonl')
    ap.add_argument('--add-arm', action='append', default=[],
                    metavar='LABEL=DIR', help='repeatable; the FIRST one is "we"')
    ap.add_argument('--json', default='')
    args = ap.parse_args(argv)

    tasks = load_tasks(args.tasks)
    frameworks = load_frameworks(args.dataset)
    print(f'task universe: {len(tasks)} tasks; '
          f'frameworks: {len(frameworks)} ({", ".join(l for l, _ in frameworks)})')

    arms: Dict[str, dict] = {}
    for spec in args.add_arm:
        label, _, root = spec.partition('=')
        reports = load_dir(root)
        if not reports:
            print(f'--- {label}: no readable reports under {root}')
            continue
        recs = collect(tasks, frameworks, reports)
        res = {'label': label, 'dir': root, 'criteria_with_spans': len(recs),
               'cells': [cells(recs, K, strict)
                         for K in (4, 5, 6, 7) for strict in (False, True)]}
        print(f'\n=== {label}  ({len(reports)} reports, '
              f'{len(recs)} criteria with spans)')
        show(res)
        arms[label] = res

    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        out = {'task_universe': len(tasks),
               'frameworks': [l for l, _ in frameworks],
               'total_criteria_denominator': TOTAL_CRITERIA,
               'arms': arms}
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        print(f'\nwrote {args.json}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
