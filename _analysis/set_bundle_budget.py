#!/usr/bin/env python3
"""Set the chapter-bundle budget/excerpt constants and rebuild the bounder.

The first cut of the bundle fix used a 19,000-char budget with 700-char note
excerpts.  Measured against the real bundles (a chapter carries ~11-13 note
cards of ~5.5 KB each) that starved the evidence side: the checklist ate the
budget and most notes were dropped.  The truncated framework default (a
20,000-char head+tail slice) is no longer the binding limit once the tool
declares ``SELF_MANAGED_OUTPUT``, so the self-imposed budget can be larger and
spend its space on evidence rather than on a broken JSON slice.

This script rewrites the helper region in every tree with:

  * a 40,000-char self-imposed budget (about 10K tokens),
  * 1,200-char note excerpts (a card's KEY FACTS plus context),
  * no mutation of the caller's mapping (the first cut popped the caller's
    own ``notes_content`` list and replaced note dicts in place).

Usage: python set_bundle_budget.py [--repo PATH ...] [--check]
"""

import argparse
import ast
import os
import sys

B = '<HOST_WORKSPACE>'
DEFAULT_REPOS = [f'{B}/ms-agent/ms-agent', f'{B}/ms-agent-r2']
REL = 'projects/deep_research/v2/tools/report_tool.py'

START = '_BUNDLE_CHAR_BUDGET = '
END = '\ndef _ensure_dir(path: str) -> None:'

NEW_REGION = '''_BUNDLE_CHAR_BUDGET = 40000
_NOTES_EXCERPT_CHARS = 1200
_NOTES_EXCERPT_MIN_CHARS = 160
_CHECKLIST_MAX_ENTRIES = 300
_CHECKLIST_MAX_CHARS = 10000

_BUNDLE_FIELD_ORDER = (
    'status',
    'chapter_id',
    'chapter_title',
    'chapter_goals',
    'claim_checklist',
    'claim_checklist_note',
    'claim_checklist_truncated',
    'evidence_count',
    'meta_path',
    'notes_content',
    'notes_omitted',
    'notes_omitted_note',
)


def _order_bundle_fields(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """Serialize the coverage checklist before the bulky evidence payload."""
    ordered: Dict[str, Any] = {}
    for key in _BUNDLE_FIELD_ORDER:
        if key in bundle:
            ordered[key] = bundle[key]
    for key, value in bundle.items():
        if key not in ordered:
            ordered[key] = value
    return ordered


def _bound_bundle_payload(bundle: Dict[str, Any],
                          budget: int = _BUNDLE_CHAR_BUDGET) -> Dict[str, Any]:
    """Keep the chapter bundle under ``budget`` chars, coverage list first.

    The checklist is never dropped before the note excerpts are: the checklist
    is what the writer is required to satisfy, so it survives as long as it can
    fit at all.  Evidence is squeezed in the other direction -- first by
    shortening each card to its ``KEY FACTS`` plus a little context, then by
    omitting whole cards from the tail (the writer can always fetch them by id).

    The caller's mapping is never modified: lists are copied before trimming.
    """
    bundle = dict(bundle)
    notes = [dict(entry) for entry in (bundle.get('notes_content') or [])]
    originals = [entry.get('content') or '' for entry in notes]

    def _apply_excerpt(limit: int) -> None:
        for entry, body in zip(notes, originals):
            if len(body) > limit:
                entry['content'] = body[:limit] + ' …[excerpt truncated]'
            else:
                entry['content'] = body

    for limit in (_NOTES_EXCERPT_CHARS, 800, 480, 240,
                  _NOTES_EXCERPT_MIN_CHARS):
        _apply_excerpt(limit)
        bundle['notes_content'] = notes
        if len(_json_dumps(_order_bundle_fields(bundle))) <= budget:
            break

    omitted: List[str] = []
    while (len(notes) > 1
           and len(_json_dumps(_order_bundle_fields(bundle))) > budget):
        dropped = notes.pop()
        omitted.append(str(dropped.get('note_id', '?')))
    bundle['notes_content'] = notes

    if omitted:
        bundle['notes_omitted'] = omitted
        bundle['notes_omitted_note'] = (
            'These notes were left out of this bundle so it stays within the '
            'tool output budget; fetch the ones you still need with '
            'evidence_store---get_note (a few targeted reads, not a sweep).')

    checklist = list(bundle.get('claim_checklist') or [])
    if checklist:
        bundle['claim_checklist'] = checklist
        dropped_entries = 0
        while (checklist
               and len(_json_dumps(_order_bundle_fields(bundle))) > budget):
            checklist.pop()
            dropped_entries += 1
            if dropped_entries % 25 == 0:
                bundle['claim_checklist'] = checklist
        if dropped_entries:
            bundle['claim_checklist_truncated'] = True

    return _order_bundle_fields(bundle)
'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', action='append', default=None)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()

    rc = 0
    for repo in (args.repo or DEFAULT_REPOS):
        path = os.path.join(repo, REL)
        print(f'== {path}')
        if not os.path.exists(path):
            print('  FAIL missing')
            rc = 2
            continue
        text = open(path, encoding='utf-8').read()
        if START not in text or END not in text:
            print('  FAIL helper region markers absent')
            rc = 3
            continue
        i = text.index(START)
        j = text.index(END, i)
        new_text = text[:i] + NEW_REGION + text[j + 1:]

        if 'notes = bundle.get(' not in text and new_text == text:
            print('  already up to date')
            continue
        if args.check:
            print(f'  (dry run, would change {len(new_text) - len(text):+d} chars)')
            continue
        try:
            ast.parse(new_text)
        except SyntaxError as exc:
            print(f'  FAIL ast.parse: {exc}')
            rc = 5
            continue
        tmp = path + '.budget.tmp'
        with open(tmp, 'w', encoding='utf-8') as fh:
            fh.write(new_text)
        os.replace(tmp, path)
        back = open(path, encoding='utf-8').read()
        for marker in ('_BUNDLE_CHAR_BUDGET = 40000',
                       '_NOTES_EXCERPT_CHARS = 1200',
                       'bundle = dict(bundle)'):
            if marker not in back:
                print(f'  FAIL post-verify: {marker!r} absent')
                rc = 4
                break
        ast.parse(back)
        print(f'  wrote {path} ({len(back) - len(text):+d} chars)')
    return rc


if __name__ == '__main__':
    sys.exit(main())
