"""Decide whether the 27.4% 'worklist does not discriminate' reading was real.

`worklist_triage.py` measured coverage of the r5 arm's prose criteria from the
*assertion worklist text as echoed in ms_agent.log*.  A pre-flight rebuild of the
same list from the same notes scored 71.0%.  One of the two is measuring the
wrong thing.  This script scores three sources against the same ground truth,
for the same six r5 tasks:

  (a) rebuilt  - r5 code re-run on that task's final evidence notes
  (b) log_echo - the worklist block as printed in ms_agent.log
  (c) notes    - the whole notes corpus (upper bound reference)

Ground truth = rows of criterion_layer_r5.json with layer=='report' and
score==0 (i.e. the criterion's span *is* in the report, so the facts were at
hand, yet the judge scored it 0), split into the target/control cells the
triage used: target = span present in the notes, control = span absent from the
notes.  Emits strict (verbatim substring) and relaxed (>=60% of the span's
characters covered by some line) hit rates.

Usage:
  triage_artifact.py --rows _analysis/results/criterion_layer_r5.json \
      --runs .../runs_r5/ms_deepresearch_v2_r5 --repo $B/ms-agent-r5 \
      [--arm r5] [--json out.json]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from typing import Dict, List, Sequence, Tuple

LOG_PREFIX_RE = re.compile(r'^\[[A-Z]+:[^\]]+\]\s+(?:\[[^\]]+\]\s+)?')


def load_tool(repo: str):
    """Import the arm's report_tool.py by path (it is not a package)."""
    tools = os.path.join(repo, 'projects', 'deep_research', 'v2', 'tools')
    sys.path.insert(0, tools)
    spec = importlib.util.spec_from_file_location(
        'rt_' + os.path.basename(repo), os.path.join(tools, 'report_tool.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def rebuild(mod, notes_dir: str, max_facts: int) -> str:
    """Reproduce the pre-r6 loop (bullets only, cap 120/12)."""
    if not os.path.isdir(notes_dir):
        return ''
    lines: List[str] = []
    used = omitted = 0
    for name in sorted(n for n in os.listdir(notes_dir) if n.endswith('.md')):
        with open(os.path.join(notes_dir, name), encoding='utf-8') as fh:
            content = fh.read()
        claims = mod._extract_key_facts(content, max_claims=12, max_chars=240)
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
            if used >= max_facts:
                omitted += 1
                continue
            used += 1
            lines.append('%d. [%s] %s' % (used, name, claim))
    return '\n'.join(lines)


def log_echo(log_path: str) -> str:
    """The worklist text as printed in the agent log, prefixes stripped.

    The printer clips every line, so this is what an offline reader can see -
    which is exactly the point of the comparison.
    """
    if not os.path.exists(log_path):
        return ''
    out: List[str] = []
    for raw in open(log_path, encoding='utf-8', errors='replace'):
        line = LOG_PREFIX_RE.sub('', raw.rstrip('\n'))
        out.append(line)
    return '\n'.join(out)


def notes_corpus(notes_dir: str) -> str:
    if not os.path.isdir(notes_dir):
        return ''
    return '\n'.join(
        open(os.path.join(notes_dir, n), encoding='utf-8').read()
        for n in sorted(os.listdir(notes_dir)) if n.endswith('.md'))


def hits(span: str, text: str, relaxed: bool) -> bool:
    if not span:
        return False
    if span in text:
        return True
    if not relaxed:
        return False
    needle = re.sub(r'\s+', '', span)
    for line in text.splitlines():
        hay = re.sub(r'\s+', '', line)
        if not hay:
            continue
        # longest common substring, approximated by 60% containment of bigrams
        if len(needle) <= 4:
            if needle in hay:
                return True
            continue
        grams = {needle[i:i + 2] for i in range(len(needle) - 1)}
        seen = sum(1 for g in grams if g in hay)
        if seen >= 0.6 * len(grams):
            return True
    return False


def rate(spans: Sequence[str], text: str) -> Tuple[int, int, int, int]:
    strict = sum(1 for s in spans if hits(s, text, False))
    relax = sum(1 for s in spans if hits(s, text, True))
    return strict, relax, len(spans), 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--rows', required=True)
    ap.add_argument('--runs', required=True)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--max-facts', type=int, default=120)
    ap.add_argument('--json')
    args = ap.parse_args()

    mod = load_tool(args.repo)
    rows = json.load(open(args.rows, encoding='utf-8'))['rows']

    # cells: both require the span to be in the notes (else any notes-derived
    # list scores 0 on the "control" side by construction - a tautology); the
    # split is by the judge's score, i.e. target = asked but NOT asserted,
    # control = asked and asserted.  n=34 controls defined by absence from the
    # notes is what an earlier draft of this script did and it proved nothing.
    cells: Dict[str, List[Dict[str, object]]] = {'target': [], 'control': []}
    for r in rows:
        if r.get('layer') != 'report' or r.get('score') not in (0, 1):
            continue
        tid = r.get('task_id')
        if not tid:
            continue
        ndir = os.path.join(args.runs, tid, 'evidence', 'notes')
        if not os.path.isdir(ndir):
            continue
        nc = notes_corpus(ndir)
        for span in (r.get('spans') or []):
            if not hits(span, nc, True):
                continue
            cells['control' if r['score'] == 1 else 'target'].append(
                {'tid': tid, 'span': span})

    cache: Dict[str, Dict[str, str]] = {}
    for tid in sorted({c['tid'] for v in cells.values() for c in v}):
        ndir = os.path.join(args.runs, tid, 'evidence', 'notes')
        cache[tid] = {
            'rebuilt': rebuild(mod, ndir, args.max_facts),
            'log': log_echo(os.path.join(args.runs, tid, 'ms_agent.log')),
            'notes': notes_corpus(ndir),
        }

    print('tasks: %s' % ', '.join(sorted(cache)))
    out: Dict[str, object] = {}
    for cell, items in cells.items():
        if not items:
            continue
        print('\n--- %s  n=%d' % (cell, len(items)))
        for src in ('rebuilt', 'log', 'notes'):
            s = r_ = n = 0
            for it in items:
                text = cache[it['tid']][src]
                if hits(it['span'], text, False):
                    s += 1
                if hits(it['span'], text, True):
                    r_ += 1
                n += 1
            print('    %-8s strict=%d/%d (%5.1f%%)  relaxed=%d/%d (%5.1f%%)'
                  % (src, s, n, 100.0 * s / n, r_, n, 100.0 * r_ / n))
            out.setdefault(cell, {})[src] = {
                'n': n, 'strict': s, 'relaxed': r_}
    if args.json:
        json.dump(out, open(args.json, 'w', encoding='utf-8'), indent=2)
        print('\nwrote %s' % args.json)
    return 0


if __name__ == '__main__':
    sys.exit(main())
