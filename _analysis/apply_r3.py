#!/usr/bin/env python3
"""Apply the R3 patch (name-complete querying) to the R3 tree.

R3 = R2 + a query-*targeting* patch. It is deliberately not a volume patch:
`_analysis/query_coverage.py` showed the baseline arm issues a median of 38
queries per task and that 0 of the 1887 scored names it never reported had ever
appeared in any query it issued. The failure is what was asked, not how often.

Two prompt files change, both under the deep-research v2 project:
  prompts/searcher/en/gpt5.txt   -> new "Name-Complete Querying Protocol"
  prompts/researcher/en/thinking.txt -> one matching delegation bullet

Run:  python _analysis/apply_r3.py [--root <tree>] [--check]
"""
import argparse
import hashlib
import os
import sys

DEFAULT_ROOT = "<HOST_WORKSPACE>/ms-agent-r3"
REL_SEARCHER = "projects/deep_research/v2/prompts/searcher/en/gpt5.txt"
REL_RESEARCHER = "projects/deep_research/v2/prompts/researcher/en/thinking.txt"

SEARCHER_ANCHOR = "\n# Hard Constraints\n"

SEARCHER_BLOCK = '''
# Name-Complete Querying Protocol (Mandatory)
The items that decide the outcome of these tasks are *specific names* — programmes, schemes, policies,
agencies, instruments, places and periods — and the dominant failure is not a failure to find them, it is
a failure to ever ask for them. Measured on the reference arm: **none** of the 1887 scored names it failed
to report had appeared in any query it issued, while that same arm already issued a median of 38 queries
per task (max 94). Query count, fan-out and extra rounds are therefore not the lever. Targeting is.
- **Inventory the names first.** Before your first search, extract from the task description every proper
  name, acronym, numbered instrument (act / regulation / ordinance / plan / scheme), institution, place and
  period, plus every figure-with-unit the task asks for. Add each category the task phrases as a set
  ("the main X", "each of the Y") as a slot to be filled by names. Keep this inventory in
  `search_plan_<task_id>_<task_name>.md`.
- **Every inventory name must appear verbatim in at least one query you issue.** The name alone, or the name
  plus one or two discriminative terms, is an acceptable query; a query built only from topic words is not,
  however many of them you issue. Do not pack several names into one query hoping the engine will split them.
- **Issue a name-variant query for each name.** The same entity is indexed under different strings: official
  long form, acronym, English translation or transliteration, and the language the source is written in. At
  least one query per inventory name must use a form other than the one you started from.
- **Pair names with enumerative source words** when the task asks for a set: `<name> registry`,
  `list of <name>`, `<name> schedule`, `<name> audit report`, `<name> evaluation`, `<name> statistics`,
  `<name> comparative table`, `site:gov <name>`.
- **Record coverage in the plan.** The `Round N:` lines of your plan must state which inventory names that
  round covers. Before you write your final result, list every inventory name that has not yet been queried
  and run those queries: a name you never asked for cannot be reported, and reporting it from memory is
  fabrication.
- **This is a re-targeting rule, not a volume rule.** Do not buy coverage by issuing more queries; replace
  topic-word queries with name-carrying queries.

'''

RESEARCHER_ANCHOR = (
    "  - For tasks that require evidence retrieval, delegate them to the Searcher sub-agent. "
    "Make sure to provide detailed and clear task instructions;\n"
)

RESEARCHER_ADDITION = (
    "    - **Name-complete querying.** Every delegation MUST carry the exact names it has to cover (see "
    "\u201cEnumerate before you search\u201d), and MUST instruct the Searcher that each of those names has to "
    "appear verbatim in at least one query it issues. The measured failure mode is a name that was never "
    "asked for \u2014 0 of the 1887 scored names the reference arm missed had ever appeared in one of its "
    "queries \u2014 not a name that was asked for and not found. Require the Searcher to report, for each "
    "name, either the query that carried it or \u201cnot queried\u201d.\n"
)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def patch(path: str, anchor: str, insertion: str, before: bool, check: bool) -> str:
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    if insertion.strip().splitlines()[0] in text:
        return f"already applied  {path}  sha={sha(text)}"
    n = text.count(anchor)
    if n != 1:
        raise SystemExit(f"ANCHOR NOT UNIQUE in {path}: found {n} occurrences of {anchor!r}")
    new = text.replace(anchor, insertion + anchor if before else anchor + insertion)
    if check:
        return f"would patch  {path}  {len(text)} -> {len(new)} bytes"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new)
    return f"patched  {path}  {len(text)} -> {len(new)} bytes  sha={sha(new)}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = args.root
    if not os.path.isdir(root):
        raise SystemExit(f"no such tree: {root}")
    print(patch(os.path.join(root, REL_SEARCHER), SEARCHER_ANCHOR, SEARCHER_BLOCK,
                before=True, check=args.check))
    print(patch(os.path.join(root, REL_RESEARCHER), RESEARCHER_ANCHOR, RESEARCHER_ADDITION,
                before=False, check=args.check))
    return 0


if __name__ == "__main__":
    sys.exit(main())
