#!/usr/bin/env python3
"""Arm `pf` = R1b (R1 prompts + bundle delivery fix) + the documented-public-value fallback.

Why this arm exists
-------------------
R1-pre's `analysis` delta of -9.86 pp turned out to be one task (idx 9 / task4+, 49% of all
gross movement) whose descriptive-statistics table was rendered with `未核验/未找到` in every
cell: the arm's own reporter refused to write values it could not re-derive from this run's
evidence. The baseline wrote those same values (its writer holds no evidence for them either --
`notes_36.16=0` in both arms, and baseline's own report contains them) and scored them.

So the R1 prompt package sharpened "the attached evidence is the only licensed source"
(Exhaustive Assertion Protocol) against the pre-existing `:93` instruction to answer
"insufficient / unknown / to be verified" whenever evidence is missing, and the writer resolved
the conflict toward refusal -- in exactly the tables the rubric scores.

This script adds the missing third option: state the value, mark its provenance inline, never
attach a citation to it. The two patches are:

  P1 (Hard Constraints, `:93`)  scope the refusal so it defers to the new rule
  P2 (Exhaustive Assertion Protocol) append rule 8, the fallback itself

Usage
-----
  python apply_pf.py --repo <worktree> --check     # dry-run: anchors, sizes, sha256
  python apply_pf.py --repo <worktree> --apply
  python apply_pf.py --repo <worktree> --freeze    # write _freeze/pf_* artifacts
  python apply_pf.py --repo <worktree> --apply --force   # allow base-hash mismatch

Exit codes: 2 = base hash mismatch (wrong tree), 3 = anchor not found / not unique,
4 = post-apply verification failed.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys

REL = "projects/deep_research/v2/prompts/reporter/en/gpt5.txt"

# sha256 of the file as it exists in the R1 / R1b tree (the intended base for this patch).
BASE_SHA256 = "4eae7385a6c480ab38a966c6cf81a3b96c3be8cf52b80e87d8ccba09b80f9516"

P1_OLD = (
    '- No hallucination completion: Do not use common sense to "fill in" unknown specific data, '
    "dates, definitions, or conclusion sources. If evidence is missing, write \"insufficient / "
    "unknown / to be verified,\" and try to call report_generator---commit_conflict to record the "
    "conflict/gap.\n"
)

P1_NEW = (
    '- No hallucination completion: Do not use common sense to "fill in" unknown specific data, '
    "dates, definitions, or conclusion sources. If evidence is missing, state the gap "
    '("insufficient / unknown / to be verified") or call report_generator---commit_conflict to '
    "record it -- EXCEPT for values licensed by rule 8 of the Exhaustive Assertion Protocol "
    "(Documented-public-value fallback), which must be written with the inline provenance marker "
    "that rule requires. Leaving a requested, publicly documented value unstated is not honesty, "
    "it is an omission.\n"
)

# inserted immediately after rule 7, i.e. before the blank line + "# Evidence Usage" heading.
# Rule 7 is located by its stable prefix and the WHOLE line is used as the anchor, so the patch
# does not depend on retyping the file's punctuation (em dashes, curly quotes) correctly.
P2_PREFIX = "7. **Fill every requested table cell.**"

P2_NEW_RULE = """
8. **Documented-public-value fallback (only after the evidence path is exhausted).** Tasks routinely ask for specific figures that are matters of public record -- published index statistics, official aggregates, well-known series values, standard definitions -- while this run's retrieval may simply not have surfaced them (the crawler could not re-download the series, a fetched page's table never reached the evidence store, the page was captured only in part). Refusing to state such a figure loses the item and serves nobody: a reader who asked for the number wants the number. Therefore, when ALL THREE hold -- (a) the task or outline explicitly asks for the value, (b) it is a documented public figure you can state with high confidence, (c) the attached evidence does not carry it verbatim -- you MUST still write the value in the sentence or table cell and mark its provenance inline, e.g. `OVX mean 36.16（公开文献值，未经本轮来源复核）` / `OVX mean 36.16 (public/literature value; not re-derived from this run's sources)`. Rules of use:
   - The marker is MANDATORY and must sit in the same sentence or cell as the value. Never present a fallback value as if the attached evidence carried it.
   - Never attach a numbered citation `[n]` to a fallback value, and never invent a source name, table number or publication year for it. The marker replaces the citation.
   - The fallback is FORBIDDEN for entity-specific, private, or attributed figures (a given company's own reported revenue, a specific study's stated finding, a quotation) and for anything you cannot state with high confidence. Those keep the "insufficient / unknown / to be verified" treatment.
   - Ordering of preference: a marked fallback value > an empty/omitted cell > a fabricated precise figure. If you cannot state a value confidently, give a range or a qualitative statement rather than false precision, and say why the exact figure is unavailable.
   - Use it deliberately, not everywhere: if a chapter's tables are mostly fallback values, say so once at the top of that chapter so the reader can see the report's evidence boundary.
"""


def sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    path = os.path.join(args.repo, REL)
    if not os.path.isfile(path):
        print(f"[abort] not found: {path}")
        return 3

    text = open(path, encoding="utf-8").read()
    before = sha256(path)
    print(f"target : {path}")
    print(f"sha256 : {before}  ({len(text)} chars)")
    print(f"base   : {BASE_SHA256}")
    if before != BASE_SHA256 and not args.force:
        print("[abort] base hash mismatch -- this patch is meant for the R1/R1b reporter prompt. "
              "Pass --force only if you know the tree already carries part of it.")
        return 2

    already = "Documented-public-value fallback" in text
    print(f"already patched: {already}")

    rule7_lines = [ln for ln in text.splitlines(keepends=True) if ln.startswith(P2_PREFIX)]
    print(f"anchor P2: {len(rule7_lines)} match(es) for {P2_PREFIX!r}")
    if len(rule7_lines) == 0:
        print("[abort] rule 7 not found -- this is not the R1/R1b reporter prompt.")
        return 3

    if not already:
        for name, anchor in (("P1", P1_OLD), ("P2", rule7_lines[0])):
            n = text.count(anchor)
            print(f"anchor {name}: {n} match(es)")
            if n != 1:
                print(f"[abort] anchor {name} is not unique ({n}) -- resolve by hand, do not force.")
                return 3

    if args.check:
        print("[check] would apply P1 (scope the refusal in Hard Constraints) and "
              "P2 (append rule 8 to the Exhaustive Assertion Protocol)")
        return 0

    if args.apply and not already:
        new = text.replace(P1_OLD, P1_NEW, 1).replace(rule7_lines[0], rule7_lines[0] + P2_NEW_RULE, 1)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
        print(f"[apply] wrote {len(new)} chars (+{len(new) - len(text)})")

    # ---- verification: read back from disk, never trust the in-memory strings ----
    back = open(path, encoding="utf-8").read()
    problems = []
    if "Documented-public-value fallback" not in back:
        problems.append("rule 8 heading missing from disk")
    if "which must be written with the inline provenance marker" not in back:
        problems.append("P1 amendment missing from disk")
    if "EXCEPT for values licensed by rule 8" in back:
        pass
    else:
        problems.append("P1 scope text missing")
    if back.count("public/literature value; not re-derived from this run's sources") != 1:
        problems.append("marker example not present exactly once (rule 8 body)")
    if back.count("8. **Documented-public-value fallback") != 1:
        problems.append("rule 8 numbering wrong")
    # the original absolute refusal sentence must no longer be present verbatim
    if P1_OLD.strip() in back:
        problems.append("old :93 sentence still present verbatim")
    if problems:
        print("[abort] post-apply verification failed:")
        for p in problems:
            print(f"  - {p}")
        return 4

    print("[ok] verified on disk: rule 8 present, :93 scoped, rule count = 8, marker example once")
    print(f"sha256 : {sha256(path)}")

    if args.freeze:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        fz = os.path.join(root, "_freeze")
        os.makedirs(fz, exist_ok=True)
        base = os.path.join(args.repo, "..", "ms-agent", "ms-agent")
        head = subprocess.run(["git", "-C", args.repo, "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        diff = subprocess.run(["git", "-C", args.repo, "diff"], capture_output=True, text=True).stdout
        with open(os.path.join(fz, "pf_head.txt"), "w", encoding="utf-8") as fh:
            fh.write(head + "\n")
        with open(os.path.join(fz, "pf_only.diff"), "w", encoding="utf-8") as fh:
            fh.write(diff)
        h = subprocess.run(["sha256sum", REL], cwd=args.repo, capture_output=True, text=True).stdout
        with open(os.path.join(fz, "pf_hashes.txt"), "w", encoding="utf-8") as fh:
            fh.write(h)
        print(f"[freeze] wrote _freeze/pf_head.txt, pf_only.diff ({len(diff)} B), pf_hashes.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
