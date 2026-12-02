#!/usr/bin/env python3
"""apply_r4.py -- R4 = R2b + the task-statement requirement ledger (reporter prompt only).

Why this and not a checker: round 11 located the single largest recoverable mass in the score map --
the 824 baseline report-layer criteria (21.2% of all quote-bearing criteria, +0.216 of the +0.348 total
headroom) whose quoted span IS in the report and which still scored 0, with the judge complaining in
81.5% of cases that the report "mentions X but does not state Y". 77.7% of report-layer criteria are
named verbatim in the task statement, and the zeros are named *more* often than the ones (80.3% vs
75.0%). Three zero-credit instruments (coverage framing, bag-of-words attribution, sentence-level
assertiveness) all failed to separate zeros from ones well enough to become a guard -- entity presence
is a formatting-level property, assertion is a proposition-level one, and string matching cannot bridge
them. So the fix has to be a generation-time obligation, and the only seed that has not yet been tried
is the task statement itself: R1's assertion protocol was seeded from the *notes*, which is why it
converted the criteria it could reach and no more.

The ledger is deliberately prompt-only (R3's precedent): one edited file, `diff -rq` proves it.

Usage:  apply_r4.py [--root DIR] [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys

DEFAULT_ROOT = "<HOST_WORKSPACE>/ms-agent-r4"
REL_REPORTER = "projects/deep_research/v2/prompts/reporter/en/gpt5.txt"

ANCHOR = "\n# Evidence Usage and Re-ranking Rules\n"

BLOCK = """
# Requirement Ledger Protocol (Mandatory)

The task statement at the top of your instructions is the grading contract: measured on a baseline run,
77.7% of the criteria a judge eventually scores are named verbatim in it, and the single most common
judge complaint about a report that *does* mention the right subject is that it **"mentions X but does
not state Y"**. A report can therefore discuss every required topic and still score zero, because
discussion is not assertion. This protocol exists to make the difference explicit. Follow it in order.

1. **Build the ledger before you plan chapters.** Read the task statement and restate every explicit
   requirement it makes as one line, in the task's own words and language, in the file
   `reports/requirement_ledger.md`. A requirement is explicit when the task names it: "define X",
   "explain the historical origin of Y", "provide data points for 1998-2021", "compare A and B",
   "state whether C". Do not merge two requirements into one line and do not paraphrase a requirement
   into a topic ("land finance" is a topic, "explain that land finance stems from the 1994 tax-sharing
   reform" is a requirement).
2. **Each ledger line must be answered by an asserting sentence.** For every line, the final report must
   contain at least one sentence that *states the proposition the requirement asks for*, carrying the
   concrete value, date, name, mechanism or direction of change that the requirement is about. Naming
   the subject and describing its context is not an assertion. Placeholders, section titles, table
   headers, bullet labels and figure captions are not assertions; neither is a sentence that only says
   the matter is complex, debated, or hard to determine.
3. **Hedging is not asserting.** A sentence whose operative content is a hedge --
   "possible", "may", "might", "could", "unclear", "remains to be seen", "potentially", or the Chinese
   equivalents -- does not answer a ledger line. If the evidence genuinely does not settle the
   proposition, still state what the evidence *does* establish, and mark the rest with the marker
   required by the confidentiality/uncertainty rule below. Do not dilute a stated fact into a hedge in
   order to be safe: an overstated hedge is scored exactly like a mention.
4. **Where the requirement asks for a value, put the value in the sentence.** If the task asks for
   specific data points, periods, shares, dates or amounts, the asserting sentence must contain that
   value and its unit and scope; a sentence that says "several studies report figures in this range"
   answers nothing. Tables count only for the cells that actually state a value -- a table of "not
   verified" cells asserts nothing, so state what you can in prose next to it.
5. **Audit before you finish.** When the report is drafted, re-read `reports/requirement_ledger.md`
   against `reports/report.md` and list, in your own reasoning, every ledger line that no asserting
   sentence answers. Then either write the missing assertion (from the evidence you have) or, if the
   evidence truly lacks it, write the sentence stating what is known and mark the missing value
   explicitly where the value belongs. A ledger line may not be left silently unanswered.
6. **The ledger is seeded by the task, never by the notes.** Do not derive it from what the evidence
   store happens to contain -- that produces a ledger of everything you already found and answers
   nothing about what was asked. If a ledger line's subject was never retrieved, that is a finding to
   report, not a line to delete. Keep the ledger file in place when you finish: it is part of the
   working artifacts.
"""


def sha(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def patch(path: str, anchor: str, insertion: str, check: bool) -> bool:
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    marker = insertion.strip().splitlines()[0]
    if marker in text:
        print(f"[skip] already patched: {path}")
        return False
    n = text.count(anchor)
    if n != 1:
        print(f"[fail] anchor found {n} times in {path} (need exactly 1)")
        return False
    if check:
        print(f"[check] would insert {len(insertion)} chars into {path}")
        return True
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace(anchor, insertion + anchor))
    print(f"[ok] patched {path}  {len(text)} -> {len(text) + len(insertion)} chars  sha {sha(path)[:16]}")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    target = os.path.join(args.root, REL_REPORTER)
    if not os.path.isfile(target):
        print(f"[fail] missing {target}", file=sys.stderr)
        return 2
    patch(target, ANCHOR, BLOCK, args.check)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
