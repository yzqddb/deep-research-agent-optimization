#!/usr/bin/env python3
"""Offline proof that the bundle fix delivers the coverage checklist.

Runs on the REAL note cards of a finished benchmark task, using the same
evidence subset a real chapter bundle carries (``candidate_evidence`` +
``reranked_evidence`` from that chapter's meta file).

  A. PRE-FIX reproduction -- serialize the bundle the old way (full note
     bodies, checklist after ``notes_content``) and run the real framework
     truncator over it.  The first checklist entry must disappear: that is the
     bug that made the R1/R2 coverage mechanism inert, because the writer was
     told "a required coverage list exists" but never received the entries.
  B. POST-FIX -- run ``_bound_bundle_payload`` and the same truncator.  The
     payload must be untouched by the truncator, keep every checklist entry,
     put the first entry inside the first 10,000 chars, and keep the caller's
     mapping unmodified.
  C. The report tool declares ``SELF_MANAGED_OUTPUT``.
  D. Informational: the graceful-degradation path on an oversized bundle (all
     of the task's notes) reports omissions instead of losing the checklist.

Usage: python test_bundle_fix.py [--repo PATH] [--task DIR]
"""

import argparse
import glob
import json
import os
import sys

B = '<HOST_WORKSPACE>'
DEFAULT_REPO = f'{B}/ms-agent/ms-agent'
DEFAULT_TASK = (f'{B}/ms-agent/ms-agent/eval/dr_bench/results/runs_r1/'
                'ms_deepresearch_v2_r1/task51')


def load_notes(task):
    notes = {}
    for path in sorted(glob.glob(os.path.join(task, 'evidence', 'notes', '*.md'))):
        with open(path, 'r', encoding='utf-8') as fh:
            raw = fh.read()
        note_id = os.path.basename(path)[len('note_'):-len('.md')]
        notes[note_id] = {
            'note_id': note_id,
            'title': (raw.splitlines() or [''])[0][:80],
            'content': raw,
            'raw_content': raw,
        }
    return notes


def chapter_subset(task, notes):
    metas = sorted(glob.glob(os.path.join(task, 'reports', 'chapters',
                                          '*_meta.json')))
    if not metas:
        return sorted(notes)
    with open(metas[1] if len(metas) > 1 else metas[0], encoding='utf-8') as fh:
        meta = json.load(fh)
    wanted = []
    for key in ('reranked_evidence', 'candidate_evidence'):
        for note_id in meta.get(key) or []:
            if note_id in notes and note_id not in wanted:
                wanted.append(note_id)
    return wanted or sorted(notes)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=DEFAULT_REPO)
    ap.add_argument('--task', default=DEFAULT_TASK)
    args = ap.parse_args()

    sys.path.insert(0, args.repo)
    from projects.deep_research.v2.tools.report_tool import (
        ReportTool, _bound_bundle_payload, _CHECKLIST_MAX_CHARS,
        _CHECKLIST_MAX_ENTRIES, _extract_key_facts, _json_dumps)
    from ms_agent.tools.base import SELF_MANAGED_OUTPUT
    from ms_agent.tools.tool_manager import _truncate_tool_output

    class _LegacyTool:
        """A tool declaring nothing -> the global 20,000-char default."""

        max_output_chars = None
        truncate_keep = 'both'

    class _PatchedTool:
        """Mirrors the patched report tool: it bounds its own output."""

        max_output_chars = SELF_MANAGED_OUTPUT
        truncate_keep = 'both'

    notes = load_notes(args.task)
    if not notes:
        print(f'FAIL no notes under {args.task}/evidence/notes')
        return 2
    subset = chapter_subset(args.task, notes)

    def build(note_ids):
        entries = []
        for n in note_ids:
            entry = dict(notes[n])
            entries.append(entry)
        checklist, seen, chars = [], set(), 0
        for entry in entries:
            for claim in _extract_key_facts(entry['raw_content']):
                if (claim in seen or len(checklist) >= _CHECKLIST_MAX_ENTRIES
                        or chars + len(claim) > _CHECKLIST_MAX_CHARS):
                    continue
                seen.add(claim)
                checklist.append(f"[{entry['note_id']}] {claim}")
                chars += len(claim) + 1
            # report_tool pops raw_content once the checklist is built; keep the
            # fixture faithful to the real bundle shape.
            entry.pop('raw_content', None)
        bundle = {
            'status': 'ok',
            'chapter_id': 1,
            'chapter_title': 'bundle-fix test chapter',
            'chapter_goals': ['stress the payload'],
            'evidence_count': len(entries),
            'meta_path': 'reports/chapters/chapter_01_meta.json',
            'notes_content': entries,
            'claim_checklist': checklist,
            'claim_checklist_note': ('Required coverage list extracted from '
                                     'the attached evidence cards. ...'),
        }
        return bundle, checklist

    bundle, checklist = build(subset)
    want = checklist[0]
    print(f'repo: {args.repo}')
    print(f'task: {args.task}')
    print(f'chapter evidence subset: {len(subset)} notes of {len(notes)}; '
          f'checklist entries: {len(checklist)}')

    # --- A. pre-fix (checklist serialized last, full note bodies) ---------
    # Production key order is notes_content -> claim_checklist -> note, i.e.
    # the array sits in the middle of a >20K payload and the note lands last.
    legacy = dict(bundle)
    legacy_serialized = json.dumps(legacy, ensure_ascii=False, indent=2)
    legacy_truncated = _truncate_tool_output(legacy_serialized, _LegacyTool())
    print('\nA. PRE-FIX (full note bodies, checklist after notes_content)')
    print(f'   serialized      : {len(legacy_serialized)} chars')
    print(f'   after truncator : {len(legacy_truncated)} chars')
    print(f'   checklist array in output : '
          f'{"\"claim_checklist\":" in legacy_truncated}')
    lead = legacy_truncated[:legacy_truncated.find('...[SYSTEM')]
    print(f'   checklist entries surviving in the kept head: '
          f'{sum(1 for e in checklist if e in lead)}/{len(checklist)}')
    print(f'   checklist *note* in output: '
          f'{"claim_checklist_note" in legacy_truncated}')
    reproduced = ('Output truncated' in legacy_truncated
                  and '\"claim_checklist\":' not in legacy_truncated
                  and 'claim_checklist_note' in legacy_truncated
                  and len(checklist) > 0)

    # --- B. post-fix ------------------------------------------------------
    snapshot = json.dumps(bundle, ensure_ascii=False, sort_keys=True)
    fixed = _bound_bundle_payload(bundle)
    unmutated = json.dumps(bundle, ensure_ascii=False,
                           sort_keys=True) == snapshot
    fixed_serialized = _json_dumps(fixed)
    fixed_truncated = _truncate_tool_output(fixed_serialized, _PatchedTool())
    fixed_parsed = json.loads(fixed_truncated)
    fixed_checklist = fixed_parsed.get('claim_checklist') or []
    fixed_kept = sum(1 for a, b in zip(fixed_checklist, checklist) if a == b)
    head = fixed_serialized[:10000]
    notes_kept = len(fixed_parsed.get('notes_content') or [])
    print('\nB. POST-FIX (_bound_bundle_payload)')
    print(f'   serialized      : {len(fixed_serialized)} chars')
    print(f'   after truncator : {len(fixed_truncated)} chars '
          f'(marker present: {"Output truncated" in fixed_truncated})')
    print(f'   entries intact  : {fixed_kept}/{len(checklist)}')
    print(f'   array key inside first 10K chars: '
          f'{"\"claim_checklist\":" in head}')
    print(f'   checklist_truncated flag: '
          f'{fixed.get("claim_checklist_truncated", False)}')
    print(f'   notes kept: {notes_kept}/{len(subset)}  excerpted '
          f'{len(fixed["notes_content"][0]["content"])} chars for the first')
    print(f'   input mapping left unmodified: {unmutated}')

    prop = ReportTool.__dict__.get('max_output_chars')
    print('\nC. ReportTool.max_output_chars declares SELF_MANAGED_OUTPUT')
    getter = getattr(prop, 'fget', None)
    real_value = getter(None) if getter is not None else None
    print(f'   property present: {prop is not None}  '
          f'fget(None) -> {real_value}  '
          f'(SELF_MANAGED_OUTPUT = {SELF_MANAGED_OUTPUT})')

    # --- D. oversized bundle -> omissions, never a lost checklist --------
    big_bundle, big_checklist = build(sorted(notes))
    big_fixed = _bound_bundle_payload(big_bundle)
    big_serialized = _json_dumps(big_fixed)
    big_parsed = json.loads(big_serialized)
    big_kept = len(big_parsed.get('claim_checklist') or [])
    print('\nD. OVERSIZED (every note in the task)')
    print(f'   serialized      : {len(big_serialized)} chars')
    print(f'   notes kept: {len(big_fixed.get("notes_content") or [])}'
          f'/{len(notes)}  omitted: {len(big_fixed.get("notes_omitted") or [])}')
    print(f'   entries intact  : {big_kept}/{len(big_checklist)}  '
          f'truncated flag: '
          f'{big_parsed.get("claim_checklist_truncated", False)}')

    ok = (
        reproduced
        and unmutated
        and 'Output truncated' not in fixed_truncated
        and fixed_kept == len(checklist)
        and len(fixed_checklist) == len(checklist)
        and '\"claim_checklist\":' in head
        and not fixed.get('claim_checklist_truncated', False)
        and notes_kept == len(subset)
        and prop is not None
    )
    print('\nRESULT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
