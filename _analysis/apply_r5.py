#!/usr/bin/env python3
"""Build the r5 arm: R2 + a note-seeded assertion worklist.

    apply_r5.py [--root .../ms-agent-r5] [--check]

Why this patch (playbook 7m): the largest addressable cell in the baseline is
"prose-carried, score-0 criteria whose quote span IS in the writer's own notes"
(346 criteria = +0.0892 of total).  The writer had the fact and did not assert it.
Asking for "exhaustiveness" (R1) moved carriage but not that cell.  The change is
to hand the writer a concrete, deterministic list of the facts it already holds.

Two edits, both single-variable against the r2 tree:
  1. projects/deep_research/v2/tools/report_tool.py
       - new async method get_assertion_worklist()
       - its Tool schema entry in _get_tools_inner
  2. projects/deep_research/v2/prompts/reporter/en/gpt5.txt
       - "# Assertion Ledger Protocol (Mandatory)" section
"""
import argparse
import hashlib
import os
import shutil
import sys

B = "<HOST_WORKSPACE>"
DEFAULT_ROOT = os.path.join(B, "ms-agent-r5")
TOOL_REL = "projects/deep_research/v2/tools/report_tool.py"
PROMPT_REL = "projects/deep_research/v2/prompts/reporter/en/gpt5.txt"

METHOD = '''
    async def get_assertion_worklist(self, max_facts: int = 120) -> str:
        """Return a note-seeded, numbered list of facts that must be asserted.

        Deterministic (no model call): reads the writer's own evidence notes
        (``<work>/evidence/notes/*.md``) and itemizes their claims, so the
        writer gets a concrete checklist of what it already holds instead of a
        vague instruction to be exhaustive.
        """
        notes_dir = self._paths()['evidence_notes_dir']
        names: List[str] = []
        if os.path.isdir(notes_dir):
            names = sorted(n for n in os.listdir(notes_dir)
                           if n.endswith('.md'))
        lines: List[str] = []
        used = 0
        omitted = 0
        for name in names:
            try:
                with open(os.path.join(notes_dir, name), encoding='utf-8') as fh:
                    content = fh.read()
            except Exception:
                continue
            claims = _extract_key_facts(content, max_claims=12,
                                        max_chars=240)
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
                if used >= max_facts:
                    omitted += 1
                    continue
                used += 1
                lines.append('%d. [%s] %s' % (used, name, claim))
        if not lines:
            return ('No evidence notes found yet. Build the evidence store '
                    'before requesting the assertion worklist.')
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

TOOL_ENTRY = '''                Tool(
                    tool_name='get_assertion_worklist',
                    server_name=self.SERVER_NAME,
                    description=
                    ('Return a numbered list of the claim-level facts already '
                     'held in the evidence notes. Every listed item must appear '
                     'in the report as an explicit declarative sentence, not as '
                     'a heading, table cell, bullet or bare mention. Call this '
                     'before assembling the draft and walk the list chapter by '
                     'chapter. Deterministic: no model call, no new facts.'),
                    parameters={
                        'type': 'object',
                        'properties': {
                            'max_facts': {
                                'type': 'integer',
                                'description':
                                'Maximum number of facts to list.',
                                'default': 120,
                            },
                        },
                        'required': [],
                        'additionalProperties': False,
                    },
                ),
'''

PROMPT_BLOCK = '''
# Assertion Ledger Protocol (Mandatory)
Presence is not assertion. Before you assemble the draft:
1. Call report_generator---get_assertion_worklist. It returns a numbered list of the facts already held in the evidence store.
2. Every numbered item must appear in the report as an explicit declarative sentence that carries the value, date, name, mechanism or direction, inside the chapter that owns it. A heading, a table cell, a bullet, or a bare mention of the entity is NOT an assertion - the judge reads the sentence, not the table.
3. Walk the list chapter by chapter. If an item is missing from that chapter, write the sentence now, using the evidence in that chapter's bundle. Never leave an item unasserted merely because the outline did not mention it.
4. If two sources disagree on an item, assert the better-sourced value and record the disagreement with report_generator---commit_conflict.
5. Assert only what the evidence supports. An item you cannot support is left out, not hedged into a mention, and never invented.
'''


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def patch(root, check=False):
    tool = os.path.join(root, TOOL_REL)
    prompt = os.path.join(root, PROMPT_REL)
    for p in (tool, prompt):
        if not os.path.exists(p):
            print("[fail] missing %s" % p)
            return 1

    ts = open(tool, encoding="utf-8").read()
    ps = open(prompt, encoding="utf-8").read()

    if "get_assertion_worklist" in ts:
        print("[skip] report_tool.py already patched")
    else:
        anchor = "\n    async def call_tool(self, server_name: str, *, tool_name: str,\n"
        if ts.count(anchor) != 1:
            print("[fail] method anchor found %d times" % ts.count(anchor))
            return 1
        ts = ts.replace(anchor, METHOD + anchor)

        anchor2 = "\n            ]\n        }\n        return tools"
        if ts.count(anchor2) != 1:
            print("[fail] schema anchor found %d times" % ts.count(anchor2))
            return 1
        ts = ts.replace(anchor2, "\n" + TOOL_ENTRY + "            ]\n        }\n        return tools")
        if check:
            print("[ok] --check: method + schema would be inserted")
        else:
            open(tool, "w", encoding="utf-8").write(ts)
            print("[ok] patched report_tool.py  %d chars  sha %s"
                  % (len(ts), sha(tool)[:16]))

    if "Assertion Ledger Protocol" in ps:
        print("[skip] reporter prompt already patched")
    else:
        anchor = "\n# Hard Constraints\n"
        if ps.count(anchor) != 1:
            print("[fail] prompt anchor found %d times" % ps.count(anchor))
            return 1
        ps = ps.replace(anchor, PROMPT_BLOCK + anchor)
        if check:
            print("[ok] --check: protocol section would be inserted")
        else:
            open(prompt, "w", encoding="utf-8").write(ps)
            print("[ok] patched reporter prompt  %d -> %d chars  sha %s"
                  % (ps.__len__(), len(ps), sha(prompt)[:16]))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    sys.exit(patch(args.root, args.check))


if __name__ == "__main__":
    main()
