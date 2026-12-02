"""Refine the "nowhere" quoted-span bucket: is the required item truly absent,
or merely present under a different wording / degraded to a generic phrase?

r1_headroom.py treats a quoted rubric span as present only when the exact
normalized string occurs.  That is what the judge effectively checks (it wants
the specific named item), but for deciding *which pipeline stage to fix* we
need to know how much of the 65% "nowhere" bucket is:

  reworded_report : the concept is in the report, but not under the required
                    name / not itemised  -> WRITING-side fix (cheap, no search)
  notes_rewording : the concept is in the notes, but not in the report
                    -> WRITING-side fix
  partial_*       : only some component words present
  absent          : no component of the required item anywhere -> needs SEARCH

Component words are the informative words of the span (English words >= 4
chars minus stopwords; CJK bigrams).  A span counts as "present under another
wording" when most of its components occur somewhere in the text.

Usage:
    python nowhere_refine.py [--limit N] [--json out.json]
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from enum_probe import norm  # noqa: E402
import r1_headroom as R  # noqa: E402

STOP = {
    'the', 'and', 'for', 'with', 'that', 'this', 'from', 'are', 'was', 'were',
    'been', 'has', 'have', 'had', 'its', 'their', 'there', 'which', 'while',
    'into', 'than', 'then', 'them', 'they', 'also', 'such', 'about', 'over',
    'each', 'both', 'other', 'most', 'more', 'less', 'least', 'between',
    'including', 'include', 'included', 'based', 'used', 'using', 'use',
    'such', 'same', 'only', 'when', 'where', 'what', 'will', 'would', 'can',
    'could', 'should', 'may', 'might', 'must', 'not', 'but', 'all', 'any',
    'how', 'why', 'who', 'whom', 'whose', 'because', 'during', 'after',
    'before', 'under', 'above', 'below', 'these', 'those', 'some', 'many',
    'much', 'very', 'well', 'make', 'made', 'makes', 'give', 'gives', 'given',
    'state', 'states', 'stated', 'year', 'years', 'number', 'numbers',
    'percent', 'percentage', 'total', 'main', 'major', 'key', 'new', 'old',
    'first', 'second', 'third', 'last', 'next', 'per', 'via', 'etc',
    'e.g', 'i.e',
}
CJK_RE = None


def components(span: str):
    """Informative components of a quoted span (deduped, order preserved)."""
    import re
    global CJK_RE
    if CJK_RE is None:
        CJK_RE = re.compile(r'[\u4e00-\u9fff]+')
    out = []
    seen = set()

    def add(tok):
        if tok and tok not in seen:
            seen.add(tok)
            out.append(tok)

    # CJK: bigrams (rubric phrases are short; bigrams tolerate reordering)
    for block in CJK_RE.findall(span):
        if len(block) <= 2:
            add(block)
        for i in range(len(block) - 1):
            add(block[i:i + 2])
    # Latin words
    for word in re.findall(r"[a-z0-9][a-z0-9\-']{2,}", span):
        if word in STOP or len(word) < 4:
            continue
        add(word)
    return out


def ratio(comps, text):
    if not comps:
        return 0.0
    hit = sum(1 for c in comps if c in text)
    return hit / len(comps)


def classify(comps, rep, notes):
    rr = ratio(comps, rep)
    rn = ratio(comps, notes)
    if rr >= 0.6:
        return 'reworded_report', rr, rn
    if rn >= 0.6:
        return 'notes_rewording', rr, rn
    if max(rr, rn) >= 0.3:
        return 'partial', rr, rn
    return 'absent', rr, rn


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--json', default='')
    args = ap.parse_args()

    tasks = R.load_tasks()
    order = sorted(tasks)
    if args.limit:
        order = order[:args.limit]

    tally = collections.Counter()
    per_dim = collections.defaultdict(collections.Counter)
    examples = collections.defaultdict(list)
    n_tasks = 0

    for idx in order:
        task = tasks[idx]
        tid = task.get('id')
        if not tid:
            continue
        try:
            rep = norm(R.load_report_text(tid))
            notes = norm(R.load_notes_text(tid))
        except FileNotFoundError:
            continue
        if not rep or not notes:
            continue
        n_tasks += 1
        rub = (task.get('content') or {}).get('rubric') or {}
        for dim in R.DIMS:
            for span in R.spans_of(rub.get(dim, [])):
                if span in rep or span in notes:
                    continue  # exact hit: not a "nowhere" span
                comps = components(span)
                label, rr, rn = classify(comps, rep, notes)
                tally[label] += 1
                per_dim[dim][label] += 1
                if len(examples[label]) < 12:
                    examples[label].append(
                        {'idx': idx, 'dim': dim, 'span': span,
                         'ratio_report': round(rr, 3),
                         'ratio_notes': round(rn, 3)})

    total = sum(tally.values())
    print(f'tasks={n_tasks}  nowhere-classified quoted spans={total}')
    print('\n== overall ==')
    for label in ('reworded_report', 'notes_rewording', 'partial', 'absent'):
        n = tally[label]
        share = (n / total) if total else 0.0
        print(f'  {label:18s} {n:5d}  {share:6.3f}')
    print('\n== by dimension ==')
    for dim in R.DIMS:
        sub = per_dim[dim]
        tot = sum(sub.values())
        if not tot:
            continue
        parts = '  '.join(
            f'{label[:4]}={sub[label] / tot:.3f}'
            for label in ('reworded_report', 'notes_rewording', 'partial', 'absent'))
        print(f'  {dim:14s} n={tot:5d}  {parts}')
    print('\n== examples ==')
    for label in ('reworded_report', 'notes_rewording', 'absent'):
        print(f'-- {label}')
        for e in examples[label][:6]:
            print(f"   idx{e['idx']:<4d} rep={e['ratio_report']:.2f} "
                  f"notes={e['ratio_notes']:.2f}  {e['span'][:70]!r}")

    if args.json:
        with open(args.json, 'w', encoding='utf-8') as fh:
            json.dump({'tasks': n_tasks, 'total': total,
                       'overall': dict(tally),
                       'by_dim': {d: dict(c) for d, c in per_dim.items()},
                       'examples': dict(examples)}, fh,
                      ensure_ascii=False, indent=1)
        print(f'\nwrote {args.json}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
