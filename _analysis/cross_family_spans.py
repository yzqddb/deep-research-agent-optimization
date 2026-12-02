#!/usr/bin/env python3
"""Cross-family span presence: do other frameworks get the rubric's own quoted
values into their reports?

Why this exists
---------------
Everything measured so far describes ms-agent: the layer map (report 43.5% /
absent 39.7%), the "assert > retrieve > deliver" ordering, the compliance cell.
The transferable claim needs at least one *other* agent family on the same task
set.  DeepResearch Bench II ships exactly that: ``DRB2-dataset/<framework>/``
holds the full report sets of seven third-party systems for the same 132 tasks.

We cannot rebuild their evidence stores, so the layer map degenerates there
(only ``report`` and ``absent`` survive).  But the *span* question is fully
computable: for every rubric criterion we extract the quoted spans the rubric
author wrote down, and ask whether that span is present in the framework's
report.  Two rates matter:

  span rate      present spans / all spans          (how much of the rubric's
                                                     own vocabulary survived)
  criterion rate criteria with >=1 span present /   (the generous, apples-to-
                 criteria with >=1 span            apples version of our
                                                     ``report``-layer share)

Both are computed with the *same* ``norm()`` and the *same* span extractor as
``enum_probe.py`` / ``name_loss_trace.py`` so the ms-agent numbers are directly
comparable.

Anything read here is a real artifact of another system: no model calls, no
retrieval, zero credits.

Usage
-----
  python3 _analysis/cross_family_spans.py \
      --dataset "$BT/DRB2-dataset" --tasks "$BT/tasks_and_rubrics.jsonl" \
      --add-arm baseline="$BT/report_baseline/ms_deepresearch_v2_baseline" \
      --json _analysis/results/cross_family_spans.json
"""

from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
import sys
import zipfile
from typing import Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from enum_probe import norm  # noqa: E402
from name_loss_trace import spans_of  # noqa: E402

DIMS = ('info_recall', 'analysis', 'presentation')
_TAG_RE = re.compile(r'<[^>]+>')
_WS_RE = re.compile(r'\s+')
_IDX_RE = re.compile(r'idx[-_]?(\d+)', re.I)


# --------------------------------------------------------------------------- #
# report loading (four shipped formats, stdlib only)
# --------------------------------------------------------------------------- #
def _docx_text(path: str) -> str:
    with zipfile.ZipFile(path) as zf:
        name = 'word/document.xml'
        if name not in zf.namelist():
            return ''
        xml = zf.read(name).decode('utf-8', 'replace')
    xml = xml.replace('</w:p>', '\n').replace('<w:tab/>', '\t').replace('<w:br/>', '\n')
    return html.unescape(_TAG_RE.sub(' ', xml))


def _pdf_text(path: str) -> str:
    """pdftotext if the tool exists, else empty (recorded as unavailable)."""
    import subprocess
    for exe in ('pdftotext',):
        try:
            out = subprocess.run([exe, '-layout', path, '-'],
                                 capture_output=True, timeout=120)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return ''
        if out.returncode == 0:
            return out.stdout.decode('utf-8', 'replace')
    return ''


def read_report(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in ('.md', '.markdown', '.txt'):
        with open(path, 'r', encoding='utf-8', errors='replace') as fh:
            return fh.read()
    if ext in ('.html', '.htm'):
        with open(path, 'r', encoding='utf-8', errors='replace') as fh:
            return html.unescape(_TAG_RE.sub(' ', fh.read()))
    if ext == '.docx':
        return _docx_text(path)
    if ext == '.pdf':
        return _pdf_text(path)
    return ''


def load_dir(root: str) -> Dict[int, str]:
    """idx -> report text, for whichever extension this framework shipped."""
    out: Dict[int, str] = {}
    if not os.path.isdir(root):
        return out
    for name in sorted(os.listdir(root)):
        m = _IDX_RE.search(name)
        if not m:
            continue
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            continue
        text = read_report(path)
        if text.strip():
            out[int(m.group(1))] = text
    return out


# --------------------------------------------------------------------------- #
# measurement
# --------------------------------------------------------------------------- #
def blank() -> Dict[str, object]:
    return {'spans_total': 0, 'spans_present': 0,
            'crit_total': 0, 'crit_any': 0, 'crit_all': 0,
            'dims': {d: {'spans_total': 0, 'spans_present': 0,
                         'crit_total': 0, 'crit_any': 0, 'crit_all': 0}
                     for d in DIMS}}


def measure(reports: Dict[int, str], tasks: Dict[int, dict],
            only_idx: Optional[set] = None) -> Dict[str, object]:
    agg = blank()
    per_task: List[dict] = []
    for idx in sorted(reports):
        if only_idx is not None and idx not in only_idx:
            continue
        task = tasks.get(idx)
        if not task:
            continue
        raw_report = reports[idx]
        text = norm(raw_report)
        row = {'idx': idx, **blank()}
        for dim, criteria in (task.get('rub') or {}).items():
            if dim not in DIMS:
                continue
            for crit in criteria:
                spans = spans_of(crit)
                if not spans:
                    continue
                hits = [s for s in spans if norm(s) in text]
                for tgt in (agg, row):
                    tgt['spans_total'] += len(spans)          # type: ignore[operator]
                    tgt['spans_present'] += len(hits)         # type: ignore[operator]
                    tgt['crit_total'] += 1                    # type: ignore[operator]
                    if hits:
                        tgt['crit_any'] += 1                  # type: ignore[operator]
                    if len(hits) == len(spans):
                        tgt['crit_all'] += 1                  # type: ignore[operator]
                    d = tgt['dims'][dim]                      # type: ignore[index]
                    d['spans_total'] += len(spans)
                    d['spans_present'] += len(hits)
                    d['crit_total'] += 1
                    if hits:
                        d['crit_any'] += 1
                    if len(hits) == len(spans):
                        d['crit_all'] += 1
        per_task.append(row)
    return {'summary': agg, 'per_task': per_task}


def _rate(num: int, den: int) -> float:
    return (num / den) if den else 0.0


def show(label: str, res: Dict[str, object], tasks_seen: int) -> None:
    s = res['summary']                                              # type: ignore[index]
    print(f'--- {label}   (tasks={tasks_seen})')
    print(f'    span presence      {s["spans_present"]:>7}/{s["spans_total"]:<7}'
          f' = {_rate(s["spans_present"], s["spans_total"]):6.1%}')
    print(f'    criterion any-span {s["crit_any"]:>7}/{s["crit_total"]:<7}'
          f' = {_rate(s["crit_any"], s["crit_total"]):6.1%}')
    print(f'    criterion all-span {s["crit_all"]:>7}/{s["crit_total"]:<7}'
          f' = {_rate(s["crit_all"], s["crit_total"]):6.1%}')
    for dim in DIMS:
        d = s['dims'][dim]                                          # type: ignore[index]
        print(f'      {dim:<13} span {_rate(d["spans_present"], d["spans_total"]):6.1%}'
              f' ({d["spans_present"]}/{d["spans_total"]})'
              f'   any-span {_rate(d["crit_any"], d["crit_total"]):6.1%}'
              f' ({d["crit_any"]}/{d["crit_total"]})')


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', default=os.path.join('DRB2-dataset'))
    ap.add_argument('--tasks', default='tasks_and_rubrics.jsonl')
    ap.add_argument('--add-arm', action='append', default=[],
                    metavar='LABEL=DIR', help='repeatable; a report dir to score '
                    'with the same instrument (e.g. our own arms)')
    ap.add_argument('--only-idx', default='', help='csv whitelist (intersection)')
    ap.add_argument('--json', default='')
    args = ap.parse_args(argv)

    tasks = {}
    with open(args.tasks, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = obj.get('idx')
            if idx is None:
                continue
            rubric = (obj.get('content') or {}).get('rubric') or {}
            if isinstance(rubric, str):          # shipped either parsed or as JSON text
                try:
                    rubric = json.loads(rubric)
                except json.JSONDecodeError:
                    rubric = {}
            tasks[int(idx)] = {'id': obj.get('id') or '', 'rub': rubric}

    only = {int(x) for x in args.only_idx.split(',') if x.strip()} if args.only_idx else None

    out = {'task_universe': len(tasks), 'arms': {}}
    print(f'task universe: {len(tasks)} tasks, '
          f'{sum(len(v) for t in tasks.values() for v in (t.get("rub") or {}).values())} criteria\n')

    entries: List[Tuple[str, str]] = []
    if os.path.isdir(args.dataset):
        for name in sorted(os.listdir(args.dataset)):
            path = os.path.join(args.dataset, name)
            if os.path.isdir(path):
                entries.append((name, path))
    for spec in args.add_arm:
        label, _, path = spec.partition('=')
        entries.append((label, path))

    for label, root in entries:
        reports = load_dir(root)
        if not reports:
            print(f'--- {label}   (no readable reports under {root})')
            continue
        res = measure(reports, tasks, only)
        show(label, res, len(reports))
        out['arms'][label] = {'dir': root, 'tasks': len(reports),
                              'summary': res['summary'], 'per_task': res['per_task']}
        print()

    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        print(f'wrote {args.json}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
