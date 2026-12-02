"""Feasibility probe for a deterministic name-harvest step.

The strict trace says 14.6% of rubric names sit in fetched page bodies but never
make it into a note, and 53% are never fetched at all.  Before building a
"harvest entities from bodies" tool we measure, on the baseline arm:

  * how many *candidate names* such an extractor emits per task (is the list small
    enough to hand to a model?), and
  * what share of the rubric names that are present in the bodies it actually
    surfaces as candidates (does it catch the needle, or only noise?).

Run:  python _analysis/entity_harvest_probe.py --limit 30
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enum_probe as ep          # noqa: E402
import name_loss_trace as nlt    # noqa: E402

# Candidate patterns.  Deliberately conservative: these fire on the shapes that
# rubric authors quote (proper names, acronyms, 《…》, quoted titles).
ACRONYM = re.compile(r'\b([A-Z][A-Za-z]*(?:\s+[A-Z][A-Za-z]*){0,5})\s*\(([A-Z]{2,8})\)')
CJK_BOOK = re.compile(r'《([^》]{2,40})》')
QUOTED = re.compile(r'[“"]([^"”\n]{3,60})["”]')
CAPS_RUN = re.compile(r'\b([A-Z][a-z]{2,}(?:\s+(?:of|the|and|for|in|on)\s+)?(?:\s+[A-Z][a-z]{2,}){1,5})\b')
CJK_TERM = re.compile(r'[\u4e00-\u9fff]{3,12}')
STOP = {'The', 'This', 'That', 'These', 'Those', 'However', 'Therefore', 'Table', 'Figure',
        'Source', 'Note', 'Data', 'Report', 'Section', 'United', 'World', 'Global', 'National'}


def harvest(text: str) -> collections.Counter:
    found: collections.Counter = collections.Counter()
    for match in ACRONYM.finditer(text):
        found[match.group(1).strip()] += 1
        found[match.group(2)] += 1
    for match in CJK_BOOK.finditer(text):
        found[match.group(1).strip()] += 1
    for match in QUOTED.finditer(text):
        found[match.group(1).strip()] += 1
    for match in CAPS_RUN.finditer(text):
        name = match.group(1).strip()
        if name.split()[0] not in STOP and len(name) >= 8:
            found[name] += 1
    for match in CJK_TERM.finditer(text):
        found[match.group(0)] += 1
    return found


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default=nlt.DEFAULT_RUNS)
    ap.add_argument('--limit', type=int, default=30)
    ap.add_argument('--min-count', type=int, default=2)
    ap.add_argument('--max-candidates', type=int, default=400)
    ap.add_argument('--json')
    args = ap.parse_args()

    tasks = ep.load_tasks()
    by_id = {str(o.get('id')): int(o['idx']) for o in tasks.values()}
    ordered = sorted(os.listdir(args.runs))
    rows = []
    tot_cand = tot_kept = 0
    hit_in_bodies = hit_surfaced = 0
    per_task_cand = []

    for tid in ordered:
        work = os.path.join(args.runs, tid)
        if not os.path.isdir(work):
            continue
        idx = by_id.get(tid)
        if idx is None:
            continue
        bodies = nlt.workdir_bodies(work)
        if not bodies:
            continue
        counter: collections.Counter = collections.Counter()
        body_text = []
        for path in bodies:
            try:
                with open(path, 'r', encoding='utf-8', errors='replace') as handle:
                    text = handle.read()
            except OSError:
                continue
            body_text.append(text)
            counter.update(harvest(text))
        blob = ep.norm('\n'.join(body_text))
        kept = [(name, count) for name, count in counter.most_common()
                if count >= args.min_count][:args.max_candidates]
        cand_norm = {ep.norm(name).strip(" .,;:()[]{}\"'*_|-") for name, _ in kept}
        n_cand_raw = len(counter)
        tot_cand += n_cand_raw
        tot_kept += len(kept)
        per_task_cand.append(len(kept))

        # rubric names that ARE in this task's bodies -> would a harvest step show them?
        present = surfaced = 0
        for dim, items in ((tasks[idx].get('content') or {}).get('rubric') or {}).items():
            for criterion in items:
                for span in nlt.spans_of(criterion):
                    s = nlt.span_key(span)
                    if len(s) < 3 or s not in blob:
                        continue
                    present += 1
                    if any(s in c or c in s for c in cand_norm if len(c) >= 3):
                        surfaced += 1
        hit_in_bodies += present
        hit_surfaced += surfaced
        rows.append((tid, idx, round(len(kept) / max(1, len(bodies)), 1), present, surfaced))
        if len(rows) >= args.limit:
            break

    print(f'tasks probed: {len(rows)}   bodies-derived candidates: raw {tot_cand}, '
          f'kept(count>={args.min_count}) {tot_kept}, median kept/task {sorted(per_task_cand)[len(per_task_cand)//2] if per_task_cand else 0}')
    print(f'rubric names present in bodies: {hit_in_bodies}; surfaced as candidates: '
          f'{hit_surfaced} = {hit_surfaced / hit_in_bodies if hit_in_bodies else 0:.3f}')
    print('\n per task: id  idx  cand/body  in_bodies  surfaced')
    for tid, idx, ratio, present, surfaced in rows[:20]:
        print(f'   {tid:<10} {idx:>3}  {ratio:>5}      {present:>4}      {surfaced:>4}')
    if args.json:
        with open(args.json, 'w', encoding='utf-8') as handle:
            json.dump({'tasks': len(rows), 'candidates_raw': tot_cand, 'candidates_kept': tot_kept,
                       'names_in_bodies': hit_in_bodies, 'names_surfaced': hit_surfaced,
                       'per_task': rows}, handle, ensure_ascii=False, indent=1)
        print(f'\nwrote {args.json}')


if __name__ == '__main__':
    main()
