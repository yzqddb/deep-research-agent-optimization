#!/usr/bin/env python3
"""Bundle-fix patch: make the chapter bundle survive the tool-output truncator.

Root cause it fixes (see RUNBOOK §12):

    ms_agent/tools/tool_manager.py::_truncate_tool_output cuts any tool result
    longer than ``MAX_TOOL_OUTPUT_LEN`` (default 20000) down to the FIRST and
    LAST 10000 characters, splicing an ``...Output truncated...`` notice into
    the gap.  ``report_tool.prepare_chapter_bundle`` returned ~106 KB of JSON
    (every attached note carried its full body), so the cut landed mid-payload.
    ``claim_checklist`` was serialized after ``notes_content`` -- i.e. in the
    discarded middle -- so the reporter received
    ``claim_checklist_note`` ("a required coverage list exists") while the list
    itself was thrown away.  R1's coverage mechanism and R2's NAMES channel
    were therefore inert.

What this patch does (three parts, applied to the report tool source):

  1. ``ReportTool.max_output_chars`` returns ``SELF_MANAGED_OUTPUT`` so the
     generic truncator never touches the bundle.
  2. ``_bound_bundle_payload`` re-orders the JSON so the coverage checklist is
     serialized FIRST (any head-biased cut would keep it).
  3. The same function bounds the payload itself: note bodies become bounded
     excerpts, then whole notes are dropped from the tail with an explicit
     ``notes_omitted`` list, so the result stays far below the global default
     even if some other path applies it.

Usage::

    python apply_bundle_fix.py --check          # dry run, both trees
    python apply_bundle_fix.py --apply          # patch both trees
    python apply_bundle_fix.py --apply --repo /path/to/repo
    python apply_bundle_fix.py --freeze         # record hashes/diff evidence

Guard rails: every anchor must occur exactly once (else exit 3); each edit is
skipped when already applied (idempotent); after writing, the script re-reads
the file and proves every inserted text is present (else exit 4) and that the
result parses with ``ast.parse`` (else exit 5).
"""

import argparse
import ast
import hashlib
import os
import subprocess
import sys

DEFAULT_REPOS = [
    '<HOST_WORKSPACE>/ms-agent/ms-agent',
    '<HOST_WORKSPACE>/ms-agent-r2',
]

REL = 'projects/deep_research/v2/tools/report_tool.py'

A_IMPORT = 'from ms_agent.tools.base import ToolBase\n'
N_IMPORT = 'from ms_agent.tools.base import SELF_MANAGED_OUTPUT, ToolBase\n'

A_JSON = ('def _json_dumps(data: Any) -> str:\n'
          '    return json.dumps(data, ensure_ascii=False, indent=2)\n')

HELPERS = '''

# ---------------------------------------------------------------------------
# Chapter-bundle output bounding (R1/R2 experiment, see RUNBOOK §12).
#
# ``ms_agent.tools.tool_manager._truncate_tool_output`` cuts any tool result
# longer than ``MAX_TOOL_OUTPUT_LEN`` (default 20000 chars) down to the FIRST
# and LAST 10000 characters and splices an ``Output truncated`` notice into the
# gap.  The chapter bundle is JSON and used to be ~100 KB (every attached note
# travelled with its full body), so the cut landed mid-payload -- exactly where
# ``claim_checklist`` sat.  The writer got the notice "a required coverage list
# exists" with the list itself removed.
#
# Fix: (1) the tool declares ``SELF_MANAGED_OUTPUT`` so the cutter never runs;
# (2) the coverage list is serialized FIRST, so any head-biased cut keeps it;
# (3) this module bounds the payload itself, so it stays under the global
# default anyway.
# ---------------------------------------------------------------------------

_BUNDLE_CHAR_BUDGET = 19000
_NOTES_EXCERPT_CHARS = 700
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

    The checklist is never dropped before the note excerpts are, because the
    checklist is the thing the writer is required to satisfy.
    """
    notes = bundle.get('notes_content') or []
    originals = [entry.get('content') or '' for entry in notes]

    def _apply_excerpt(limit: int) -> None:
        for entry, body in zip(notes, originals):
            if len(body) > limit:
                entry['content'] = body[:limit] + ' …[excerpt truncated]'
            else:
                entry['content'] = body

    for limit in (_NOTES_EXCERPT_CHARS, 400, 240, _NOTES_EXCERPT_MIN_CHARS):
        _apply_excerpt(limit)
        if len(_json_dumps(_order_bundle_fields(bundle))) <= budget:
            break

    omitted: List[str] = []
    while (len(notes) > 1
           and len(_json_dumps(_order_bundle_fields(bundle))) > budget):
        dropped = notes.pop()
        omitted.append(str(dropped.get('note_id', '?')))

    if omitted:
        bundle['notes_omitted'] = omitted
        bundle['notes_omitted_note'] = (
            'These notes were left out of this bundle so it stays within the '
            'tool output budget; fetch the ones you still need with '
            'evidence_store---get_note (a few targeted reads, not a sweep).')

    checklist = bundle.get('claim_checklist')
    if checklist and len(_json_dumps(_order_bundle_fields(bundle))) > budget:
        while checklist and len(_json_dumps(
                _order_bundle_fields(bundle))) > budget:
            checklist.pop()
        bundle['claim_checklist_truncated'] = True

    return _order_bundle_fields(bundle)
'''

A_INIT = '    def __init__(self, config, **kwargs):\n'

PROPERTY = '''    @property
    def max_output_chars(self) -> float:
        """The chapter bundle bounds itself (see ``_bound_bundle_payload``).

        Declaring this keeps ``tool_manager._truncate_tool_output`` from
        splicing an ``Output truncated`` notice into the middle of a JSON
        payload -- which used to delete the coverage checklist before the
        writer ever saw it.
        """
        return SELF_MANAGED_OUTPUT

'''

A_TAIL = ("        if skipped:\n"
          "            out_bundle['skipped_invalid_note_ids'] = skipped\n"
          "            out_bundle['skipped_invalid_note_ids_note'] = (\n"
          "                'These ids were ignored (no evidence/notes/note_<id>.md). '\n"
          "                'Update outline candidate_evidence via update_outline if needed.'\n"
          "            )\n"
          "        return _json_dumps(out_bundle)\n")

N_TAIL = A_TAIL.replace('        return _json_dumps(out_bundle)\n',
                        '        return _json_dumps(\n'
                        '            _bound_bundle_payload(out_bundle))\n')

# (id, anchor, replacement, marker that proves this edit already landed)
# The marker is checked FIRST and globally: it is unique to its own edit, so an
# applied edit is skipped even when its anchor text survives the replacement
# (``bundle-bounder`` keeps A_JSON and appends after it).
EDITS = [
    ('import-self-managed', A_IMPORT, N_IMPORT, 'SELF_MANAGED_OUTPUT, ToolBase'),
    ('bundle-bounder', A_JSON, A_JSON + HELPERS, '_BUNDLE_CHAR_BUDGET'),
    ('max-output-chars', A_INIT, PROPERTY + A_INIT,
     'def max_output_chars(self) -> float:'),
    ('checklist-first', A_TAIL, N_TAIL, '_bound_bundle_payload(out_bundle)'),
]

# The checklist caps used to be hardcoded at 600 entries / 40,000 chars -- larger
# than the whole bundle budget, which would push the note excerpts out.  Bind
# them to the constants above so the checklist always fits at the front.
LITERAL_PASS = [
    ('len(claim_checklist) >= 600',
     'len(claim_checklist) >= _CHECKLIST_MAX_ENTRIES'),
    ('_checklist_chars + len(line) > 40000',
     '_checklist_chars + len(line) > _CHECKLIST_MAX_CHARS'),
    ('_checklist_chars > 40000', '_checklist_chars > _CHECKLIST_MAX_CHARS'),
]
LITERAL_MARKER = 'claim_checklist) >= _CHECKLIST_MAX_ENTRIES'


def sha256(path: str) -> str:
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def patch_file(path: str, apply: bool) -> int:
    with open(path, 'r', encoding='utf-8') as fh:
        text = fh.read()

    new_text = text
    report = []
    for name, anchor, replacement, marker in EDITS:
        if marker in new_text:
            report.append(f'  {name:20} already applied')
            continue
        count = new_text.count(anchor)
        if count != 1:
            print(f'  {name:20} FAIL anchor missing/ambiguous (count={count})')
            return 3
        new_text = new_text.replace(anchor, replacement, 1)
        report.append(f'  {name:20} patched')

    if LITERAL_MARKER in new_text:
        report.append(f'  {"checklist-caps":20} already applied')
    else:
        hits = 0
        for old, new in LITERAL_PASS:
            hits += new_text.count(old)
            new_text = new_text.replace(old, new)
        if hits == 0:
            print(f'  {"checklist-caps":20} FAIL caps literals not found')
            return 3
        if '40000' in new_text:
            print(f'  {"checklist-caps":20} FAIL leftover 40000 literal')
            return 3
        report.append(f'  {"checklist-caps":20} patched ({hits} literal(s))')

    if new_text == text:
        print(f'  (no change) {path}')
        for line in report:
            print(line)
        return 0

    if not apply:
        print(f'  (dry run, would change {len(new_text) - len(text):+d} chars)')
        for line in report:
            print(line)
        return 0

    tmp = path + '.bundlefix.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        fh.write(new_text)
    try:
        ast.parse(new_text)
    except SyntaxError as exc:
        os.unlink(tmp)
        print(f'  FAIL ast.parse: {exc}')
        return 5
    os.replace(tmp, path)

    back = open(path, 'r', encoding='utf-8').read()
    for name, anchor, replacement, marker in EDITS:
        if marker not in back:
            print(f'  FAIL post-verify: {name} marker {marker!r} absent')
            return 4
    if LITERAL_MARKER not in back:
        print('  FAIL post-verify: checklist caps literals absent')
        return 4
    ast.parse(back)
    print(f'  wrote {path} ({len(back) - len(text):+d} chars)')
    for line in report:
        print(line)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--freeze', action='store_true')
    ap.add_argument('--repo', action='append', default=None)
    args = ap.parse_args()
    if not (args.check or args.apply or args.freeze):
        args.check = True

    repos = args.repo or DEFAULT_REPOS
    rc = 0
    for repo in repos:
        path = os.path.join(repo, REL)
        print(f'== {path}')
        if not os.path.exists(path):
            print('  FAIL missing')
            rc = 2
            continue
        rc = patch_file(path, apply=args.apply) or rc

    if args.freeze and args.apply:
        out = '<HOST_WORKSPACE>/_freeze'
        os.makedirs(out, exist_ok=True)
        lines = []
        for repo in repos:
            path = os.path.join(repo, REL)
            lines.append(f'{sha256(path)}  {repo}')
        with open(os.path.join(out, 'bundle_fix_hashes.txt'), 'w') as fh:
            fh.write('\n'.join(lines) + '\n')
        for repo in repos:
            diff = subprocess.run(['git', '-C', repo, 'diff', '--', REL],
                                  capture_output=True, text=True).stdout
            name = os.path.basename(repo.rstrip('/'))
            with open(os.path.join(out, f'bundle_fix_{name}.diff'), 'w') as fh:
                fh.write(diff)
        print('froze _freeze/bundle_fix_{hashes.txt,*.diff}')
    return rc


if __name__ == '__main__':
    sys.exit(main())
