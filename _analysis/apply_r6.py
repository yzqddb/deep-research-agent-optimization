#!/usr/bin/env python3
"""Apply the r6 patch: sentence-level assertion worklist.

Why r6 exists
-------------
The r5 arm shipped a deterministic ``get_assertion_worklist`` tool whose
payload was measured (``_analysis/worklist_triage.py``) to contain only 27% of
the note-borne facts that the benchmark rubric asks for -- and essentially the
same 27% for criteria the writer *did* assert, i.e. the list had no
discriminating power at all.  ``_analysis/worklist_coverage.py`` then showed
that a trivial sentence-level, fact-hinted filter over the same notes reaches
99.4% coverage (median 363 claims per task) on the 132-task baseline.
So the failure was extraction, not compliance.

This script rewrites exactly three things in the r6 tree:

1. ``_extract_key_facts`` gains a sentence-level fallback (``_sentences_in``),
   so note prose -- not just ``## KEY FACTS`` bullets -- reaches the list.
2. the loop inside ``get_assertion_worklist`` moves to a module-level pure
   function ``build_assertion_worklist`` with a larger per-note quota and an
   explicit character budget, so offline pre-flight can measure its coverage
   without an LLM call; the method becomes a thin wrapper.
3. the Tool declaration's ``max_facts`` default rises 120 -> 400 (otherwise the
   model keeps passing 120 and the wider extraction is thrown away).

Usage:  python3 _analysis/apply_r6.py [--root <ms-agent-r6>] [--check]
"""
from __future__ import annotations

import argparse
import os
import sys

DEFAULT_ROOT = ('<HOST_WORKSPACE>/'
                'ms-agent-r6')
REL = 'projects/deep_research/v2/tools/report_tool.py'

SENTENCES_IN = '''_SENTENCE_SPLIT_RE = re.compile(
    r'(?<=[。！？；;])|(?<=[.!?])\\s+(?=[A-Z0-9\\u4e00-\\u9fff])')
_FACT_HINT_RE = re.compile(r'\\d')


def _sentences_in(text: str,
                  max_chars: int = 400,
                  min_chars: int = 20) -> List[str]:
    """Split markdown prose into candidate claim sentences.

    The bullet-only extractor below reaches just 27% of the note-borne facts
    that the benchmark rubric grades (measured over the 132-task baseline),
    so the worklist needs the note prose as well.  This is a deterministic
    filter, not a summariser: a fragment is kept only when it is long enough
    to carry a proposition and carries a digit (value, date, percentage or
    count) -- the shape of the facts the rubric asks for.  Sentence
    boundaries are CJK and Latin terminators.
    """
    out: List[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        bullet = _BULLET_RE.match(raw_line)
        if bullet is not None:
            line = bullet.group(1).strip()
        for piece in _SENTENCE_SPLIT_RE.split(line):
            sentence = (piece or '').strip().strip('*_ `')
            if len(sentence) < min_chars:
                continue
            if _FACT_HINT_RE.search(sentence) is None:
                continue
            out.append(sentence[:max_chars])
    return out


'''

EXTRACT_NEW = '''def _extract_key_facts(content: str,
                       max_claims: int = 200,
                       max_chars: int = 400,
                       sentence_fallback: bool = True) -> List[str]:
    """Extract the assertable claims of an evidence note.

    Primary source is the note's ``## KEY FACTS`` bullet list (the
    evidence-card completeness protocol), with a fallback to the ``## Content``
    bullets for cards that never emitted a ``KEY FACTS`` section.

    Both of those paths only ever see bullet lines and stop at ``max_claims``:
    measured on the 132-task baseline they surfaced 27% of the facts the
    rubric grades, while the same notes' prose carries 99.4% of them.  So the
    whole note is also scanned sentence by sentence and fact-hinted sentences
    are appended until the per-note quota is reached.  De-duplicated and
    truncation-bounded, so the result stays a deterministic list.
    """
    if not content:
        return []

    claims: List[str] = []
    match = _KEY_FACTS_HEADING_RE.search(content)
    if match is not None:
        tail = content[match.end():]
        # The section ends at the next heading of any level.
        stop = _ANY_HEADING_RE.search(tail)
        if stop is not None:
            tail = tail[:stop.start()]
        claims = _bullets_in(tail, max_claims, max_chars)

    if not claims:
        content_match = _CONTENT_HEADING_RE.search(content)
        if content_match is not None:
            tail = content[content_match.end():]
            stop = _ANY_HEADING_RE.search(tail)
            if stop is not None:
                tail = tail[:stop.start()]
            claims = _bullets_in(tail, max_claims, max_chars)

    if not sentence_fallback or len(claims) >= max_claims:
        return claims

    for sentence in _sentences_in(content, max_chars=max_chars):
        if _is_noise_claim(sentence):
            continue
        if any(sentence in claim or claim in sentence for claim in claims):
            continue
        claims.append(sentence)
        if len(claims) >= max_claims:
            break
    return claims


def build_assertion_worklist(notes_dir: str,
                             max_facts: int = 400,
                             per_note_max_claims: int = 40,
                             max_chars: int = 300,
                             char_budget: int = 30000) -> str:
    """Build the assertion-worklist text for an evidence-notes directory.

    Module-level and free of any model call, so offline pre-flight scripts can
    import it and measure the checklist's coverage against the benchmark
    rubric before a paid run is started.
    """
    empty = ('No evidence notes found yet. Build the evidence store '
             'before requesting the assertion worklist.')
    if not notes_dir or not os.path.isdir(notes_dir):
        return empty
    names = sorted(n for n in os.listdir(notes_dir) if n.endswith('.md'))
    lines: List[str] = []
    used = 0
    omitted = 0
    size = 0
    for name in names:
        try:
            with open(os.path.join(notes_dir, name), encoding='utf-8') as fh:
                content = fh.read()
        except Exception:
            continue
        claims = _extract_key_facts(content, max_claims=per_note_max_claims,
                                    max_chars=max_chars)
        if not claims:
            continue
        title = ''
        for raw in content.splitlines():
            if raw.startswith('# '):
                title = raw[2:].strip()[:120]
                break
        lines.append('\\n### %s  %s' % (name, title))
        for claim in claims:
            # the Content fallback repeats the note's own title as its first
            # paragraph; do not spend a worklist slot on it.
            if title and claim.strip().rstrip('\\uff1a:') == title.strip().rstrip('\\uff1a:'):
                continue
            if used >= max_facts or size >= char_budget:
                omitted += 1
                continue
            used += 1
            entry = '%d. [%s] %s' % (used, name, claim)
            lines.append(entry)
            size += len(entry)
    if not used:
        return empty
    header = (
        'ASSERTION WORKLIST - every item below is a fact you already hold.\\n'
        'Requirement: each numbered item must appear in the report as an '
        'explicit declarative sentence\\n(subject + value/date/name/'
        'mechanism/direction) inside the chapter that owns it.\\n'
        'A heading, a table cell, a bullet or a bare mention of the entity '
        'is NOT an assertion.\\n'
        'Assert only what the evidence supports: an unsupported item is '
        'left out, never hedged into a mention.\\n')
    footer = ('\\n\\n(%d facts listed%s.)' %
              (used, ', %d more omitted' % omitted if omitted else ''))
    return header + '\\n'.join(lines) + footer


'''

METHOD_NEW = '''    async def get_assertion_worklist(self, max_facts: int = 400) -> str:
        """Return a note-seeded, numbered list of facts that must be asserted.

        Deterministic (no model call): reads the writer's own evidence notes
        (``<work>/evidence/notes/*.md``) and itemizes their claims, so the
        writer gets a concrete checklist of what it already holds instead of a
        vague instruction to be exhaustive.

        The list is built by the module-level ``build_assertion_worklist`` so
        that ``_analysis/worklist_preflight.py`` can measure its rubric
        coverage offline.
        """
        return build_assertion_worklist(
            self._paths()['evidence_notes_dir'], max_facts=max_facts)

'''


def patch(text: str) -> str:
    # 1. extractor: replace _extract_key_facts wholesale, inject _sentences_in
    start = text.index('def _extract_key_facts(')
    end = text.index('def _extract_names(', start)
    text = text[:start] + SENTENCES_IN + EXTRACT_NEW + text[end:]

    # 2. method: replace the inlined loop with a thin wrapper
    mstart = text.index('    async def get_assertion_worklist(')
    mend = text.index('    async def call_tool(', mstart)
    text = text[:mstart] + METHOD_NEW + text[mend:]

    # 3. declaration: raise the advertised default and widen the description
    dstart = text.index("tool_name='get_assertion_worklist'")
    # The declaration's parameter dict always closes with 'required', and the
    # next Tool( may sit far away (or not exist in this slice at all).
    dend = text.index("'required':", dstart)
    decl = text[dstart:dend]
    new_decl = decl.replace("'default': 120", "'default': 400")
    new_decl = new_decl.replace(
        "'Maximum number of facts to list.'",
        "'Maximum number of facts to list (claim-level sentences taken from "
        "note prose as well as KEY FACTS bullets).'")
    if new_decl == decl:
        raise SystemExit('declaration anchors did not match')
    text = text[:dstart] + new_decl + text[dend:]
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=DEFAULT_ROOT)
    ap.add_argument('--check', action='store_true',
                    help='parse the patched result instead of writing it')
    args = ap.parse_args()

    path = os.path.join(args.root, REL)
    with open(path, encoding='utf-8') as fh:
        original = fh.read()
    patched = patch(original)

    import ast
    ast.parse(patched)

    if args.check:
        print('patch parses OK; %d -> %d chars (no write)'
              % (len(original), len(patched)))
        return 0

    if original == patched:
        print('already patched; nothing to do')
        return 0

    backup = path + '.pr6.bak'
    if not os.path.exists(backup):
        with open(backup, 'w', encoding='utf-8') as fh:
            fh.write(original)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(patched)
    print('patched %s' % path)
    print('  _sentences_in + build_assertion_worklist added')
    print('  get_assertion_worklist now delegates (default max_facts=400)')
    print('  Tool declaration default 120 -> 400')
    print('  backup: %s' % backup)
    return 0


if __name__ == '__main__':
    sys.exit(main())
