#!/usr/bin/env python3
"""Offline pre-flight for the r6 assertion worklist (zero Tavily credits).

Measures what the *actual patched code* in ms-agent-r6 emits, and compares it
with the ms-agent-r5 extractor that shipped in the r5 arm.

Target set = the "compliance cell" the whole r6 effort is aimed at: rubric
criteria that (a) scored 0, (b) whose expected span IS in the writer's own
evidence notes, and (c) are carried by prose rather than a bullet or a table
cell.  On the 132-task baseline that cell is 346 of 3880 criteria, i.e. 8.92%
of every possible point -- and the r5 worklist reached only 27% of it, while
reaching the *same* 27% of the criteria the writer did assert.

Control set = the same shape with score 1: what the writer did assert.  A
coverage number is only interesting if it separates target from control; the
generic sentence filter reaches 99.4% of both, which is why r6 also needs an
assertion obligation, not just better extraction.

Usage:
  python3 _analysis/worklist_preflight.py \
      --rows _analysis/results/criterion_layer_baseline.json \
      --runs "$RES/runs_baseline/ms_deepresearch_v2_baseline" \
      --tasks "$BT/tasks_and_rubrics.jsonl" \
      [--limit N] [--json OUT]

--limit bounds *rows* (report-layer criteria), not tasks: one task contributes
many rows, so a limit of N processes far fewer than N tasks.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from collections import Counter
from typing import Dict, List, Optional, Set, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = ('<HOST_WORKSPACE>/'
         'DeepResearch Bench II/DeepResearch-Bench-II')
DEFAULT_TASKS = os.path.join(BENCH, 'tasks_and_rubrics.jsonl')
DEFAULT_ROWS = os.path.join(HERE, 'results', 'criterion_layer_baseline.json')

TREES = {
    'r5_old': '<HOST_WORKSPACE>/ms-agent-r5',
    'r6_new': '<HOST_WORKSPACE>/ms-agent-r6',
}
REL = 'projects/deep_research/v2/tools/report_tool.py'

_TOKEN = re.compile(r'[0-9A-Za-z\u4e00-\u9fff]{4,}')


def load_tree(name: str, root: str):
    """Import <root>/projects/.../report_tool.py as its own module."""
    path = os.path.join(root, REL)
    if not os.path.exists(path):
        raise SystemExit('missing %s' % path)
    sys.path.insert(0, os.path.join(root, 'projects', 'deep_research', 'v2',
                                    'tools'))
    sys.path.insert(0, root)
    spec = importlib.util.spec_from_file_location('rt_' + name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def old_worklist(module, notes_dir: str) -> str:
    """Reproduce ms-agent-r5's shipped worklist for a notes directory.

    r5 has no ``build_assertion_worklist``; its loop lives inline in the async
    method and stops at ``max_claims=12`` per note / ``max_facts=120`` overall.
    This transcribes that loop against the *same* r5 ``_extract_key_facts``, so
    the comparison measures the extractor change rather than a Python port.
    """
    if not os.path.isdir(notes_dir):
        return ''
    names = sorted(n for n in os.listdir(notes_dir) if n.endswith('.md'))
    lines: List[str] = []
    used = 0
    omitted = 0
    for name in names:
        try:
            with open(os.path.join(notes_dir, name), encoding='utf-8') as fh:
                content = fh.read()
        except Exception:
            continue
        claims = module._extract_key_facts(content, max_claims=12,
                                           max_chars=240)
        if not claims:
            continue
        title = ''
        for raw in content.splitlines():
            if raw.startswith('# '):
                title = raw[2:].strip()[:120]
                break
        lines.append('\n### %s  %s' % (name, title))
        for claim in claims:
            if title and claim.strip().rstrip('\uff1a:') == title.strip().rstrip('\uff1a:'):
                continue
            if used >= 120:
                omitted += 1
                continue
            used += 1
            lines.append('%d. [%s] %s' % (used, name, claim))
    if not lines:
        return ''
    return '\n'.join(lines)


def load_tasks(path: str) -> Dict[int, Dict[str, object]]:
    out: Dict[int, Dict[str, object]] = {}
    with open(path, encoding='utf-8') as fh:
        for i, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            idx = obj.get('idx', i)
            out[int(idx)] = obj
    return out


def notes_text(work: str) -> str:
    notes_dir = os.path.join(work, 'evidence', 'notes')
    if not os.path.isdir(notes_dir):
        return ''
    parts: List[str] = []
    for name in sorted(os.listdir(notes_dir)):
        if not name.endswith('.md'):
            continue
        try:
            with open(os.path.join(notes_dir, name), encoding='utf-8') as fh:
                parts.append(fh.read())
        except Exception:
            continue
    return '\n'.join(parts)


def report_text(work: str) -> str:
    # final_report.md first: that is the file the benchmark judge reads
    # (dr_bench_runner.py:91 _find_report_md).
    for rel in ('final_report.md', 'reports/report.md'):
        path = os.path.join(work, rel)
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            with open(path, encoding='utf-8', errors='replace') as fh:
                return fh.read()
    return ''


def carriage(text: str, span: str) -> Optional[str]:
    try:
        from mention_context import contexts, strongest
    except Exception:                                       # pragma: no cover
        return None
    return strongest(contexts(text, span))


def relaxed(span: str, text: str, threshold: float = 0.6) -> bool:
    toks = _TOKEN.findall(span)
    if not toks:
        return span in text
    hit = sum(1 for t in toks if t in text)
    return hit / len(toks) >= threshold


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--rows', default=DEFAULT_ROWS)
    ap.add_argument('--runs', required=True)
    ap.add_argument('--tasks', default=DEFAULT_TASKS)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--json', default='')
    args = ap.parse_args()

    sys.path.insert(0, HERE)
    sys.path.insert(0, os.path.join(HERE, 'results'))
    tasks = load_tasks(args.tasks)
    with open(args.rows, encoding='utf-8') as fh:
        blob = json.load(fh)
    rows = blob['rows'] if isinstance(blob, dict) else blob

    trees: Dict[str, object] = {}
    for name, root in TREES.items():
        trees[name] = load_tree(name, root)
        print('loaded %-7s <- %s' % (name, root))

    # task -> (notes text, report text)
    cache: Dict[str, Tuple[str, str]] = {}
    carr_cache: Dict[Tuple[str, str], Optional[str]] = {}
    wl_cache: Dict[str, Dict[str, str]] = {}

    tally = {n: {k: Counter() for k in ('target', 'control')} for n in TREES}
    sizes: Dict[str, List[int]] = {n: [] for n in TREES}
    n_rows = 0
    seen_tasks: Set[str] = set()

    for row in rows:
        score = row.get('score')
        # Only report-carried rows can be prose-carried; the layer field
        # already tells us the span is in the report, so non-report rows are
        # skipped outright (this is where most of the runtime used to go).
        if row.get('layer') != 'report' or score not in (0, 1):
            continue
        if args.limit and n_rows >= args.limit:
            break
        idx = int(row.get('idx') or 0)
        tid = str(row.get('task_id') or '')
        if not tid:
            task = tasks.get(idx) or {}
            tid = str(task.get('id') or '')
        if not tid:
            continue
        work = os.path.join(args.runs, tid)
        if not os.path.isdir(work):
            continue
        if tid not in cache:
            cache[tid] = (notes_text(work), report_text(work))
        notes, report = cache[tid]
        if not notes or not report:
            continue
        wl: Dict[str, str] = {}
        if tid in wl_cache:
            wl = wl_cache[tid]
        else:
            ndir = os.path.join(work, 'evidence', 'notes')
            for name, module in trees.items():
                builder = getattr(module, 'build_assertion_worklist', None)
                wl[name] = (builder(ndir) if builder is not None
                            else old_worklist(module, ndir))
                sizes[name].append(wl[name].count('\n') + 1)
            wl_cache[tid] = wl
        n_rows += 1
        seen_tasks.add(tid)

        spans = [s for s in (row.get('spans') or []) if s]
        bucket = 'target' if score == 0 else 'control'
        for span in spans:
            if span not in notes:
                continue
            key = (tid, span)
            if key not in carr_cache:
                carr_cache[key] = carriage(report, span)
            if carr_cache[key] != 'prose':
                continue
            for name in TREES:
                strict = span in wl[name]
                tally[name][bucket]['n'] += 1
                tally[name][bucket]['strict'] += 1 if strict else 0
                tally[name][bucket]['relaxed'] += 1 if (
                    strict or relaxed(span, wl[name])) else 0

    print('\nrows considered: %d  (distinct tasks: %d)'
          % (n_rows, len(seen_tasks)))
    for name in TREES:
        med = sorted(sizes[name])[len(sizes[name]) // 2] if sizes[name] else 0
        for bucket in ('target', 'control'):
            c = tally[name][bucket]
            n = c['n']
            if not n:
                continue
            print('  %-7s %-7s n=%-4d strict=%3d (%5.1f%%)  relaxed=%3d (%5.1f%%)'
                  % (name, bucket, n, c['strict'], 100.0 * c['strict'] / n,
                     c['relaxed'], 100.0 * c['relaxed'] / n))
        print('  %-7s worklist lines: median %d, max %d'
              % (name, med, max(sizes[name]) if sizes[name] else 0))

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump({'rows': n_rows, 'tasks': len(seen_tasks),
                       'tally': tally, 'sizes': sizes}, fh,
                      indent=1)
        print('wrote %s' % args.json)
    return 0


if __name__ == '__main__':
    sys.exit(main())
