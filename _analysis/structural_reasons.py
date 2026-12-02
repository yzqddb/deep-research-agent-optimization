#!/usr/bin/env python3
"""What is the judge actually asking for when a *structural* criterion whose
vocabulary IS already in the report still scores zero?

Motivation
----------
`miss_split` splits the 182 criteria that >=5/7 third-party systems satisfy and
we do not into four buckets.  The biggest bucket (70 = 38.5%) is
`structural_label_only`: the criterion text is structural ("the report is
divided into three sections: 'X', 'Y', 'Z'") and the vocabulary is already in
our report, just not the task's wording.  Before spending judge time on a
label-patch counterfactual we need to know whether that bucket's zero scores
mean "the required label is not used as a heading/cell" (patchable at zero
retrieval cost) or "the required content is not actually there" (not patchable).

This script needs no arm run and no judge run: it reads the already-judged
baseline arm and buckets the *judge reasons* of report-layer zeros, structural
vs non-structural.

Usage
-----
  python3 _analysis/structural_reasons.py \
      --rows _analysis/results/criterion_layer_baseline.json \
      --examples 6 --json _analysis/results/structural_reasons.json
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from structure_compliance import KEYWORDS as STRUCT_RE, QUOTED
except Exception:  # pragma: no cover - fallback keeps the script usable alone
    STRUCT_RE = re.compile(r"section|part|table|column|row|heading|subdivision", re.I)
    QUOTED = re.compile(r"'[^']{2,80}'|\"[^\"]{2,80}\"")

MENTION = re.compile(
    r"提到|提及|称及|仅提及|但未|但没有|并未|未能|未明确|没有明确|未指出|未提供|未说明"
    r"|未涵盖|未列出|未给出|mentions|mentioned|discusses|notes|describes|includes"
    r"|covers|lists|does not|do not|not explicitly|without stating|fails to"
    r"|no explicit|merely",
    re.I,
)
NEG = re.compile(
    r"但未|但没有|并未|未能|未明确|没有明确|未指出|未提供|未说明|未涵盖|未列出|未给出"
    r"|does not|do not|not explicitly|without stating|fails to|no explicit|missing"
    r"|lacks|absent",
    re.I,
)
FMT = re.compile(
    r"格式|标题|表头|列名|命名|排版|结构|章节|table|column|heading|section|title"
    r"|format|layout|organiz|organis|label",
    re.I,
)


# A concessive reason says the report HAS related material and still failed to
# make the required statement ("虽然列出了…但未明确指出…").  That kind of zero is
# repairable by a writing rule; a bare "未提及" is not (the material is missing).
CONCESSIVE = re.compile(
    r"虽然|尽管|虽则|文中?提到|文内提到|已列出|已提及|已给出|已讨论|已描述|列出了|提到了"
    r"|提及了|给出了|讨论了|while|although|though|even though|but (?:does not|doesn't|fails)"
    r"|elsewhere",
    re.I,
)


def bucket(reason: str) -> str:
    r = reason or ""
    if CONCESSIVE.search(r):
        return "has_related_no_assertion"   # material present, required statement missing
    if NEG.search(r):
        return "absent_or_not_stated"       # no sign the material is there
    if MENTION.search(r):
        return "mention_only"               # present but not asserted
    if FMT.search(r):
        return "format"                     # framing/label/structure complaint
    return "other"


def is_structural(crit: str) -> bool:
    return bool(STRUCT_RE.search(crit or ""))


def has_literal(crit: str) -> bool:
    return bool(QUOTED.search(crit or ""))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default="_analysis/results/criterion_layer_baseline.json")
    ap.add_argument("--examples", type=int, default=6)
    ap.add_argument("--json", dest="json_out", default="")
    args = ap.parse_args()

    rows = json.load(open(args.rows))["rows"]
    zeros = [r for r in rows if r.get("score") == 0]
    if not zeros:
        print("[fail] zero scored rows; refusing to report shares", file=sys.stderr)
        return 3

    out = {"total_rows": len(rows), "zeros": len(zeros), "groups": {}}
    for name, sel in (
        ("structural_zero(span in report)", lambda r: is_structural(r["criterion"])
         and r.get("layer") == "report"),
        ("structural_zero(all layers)", lambda r: is_structural(r["criterion"])),
        ("nonstructural_zero(span in report)", lambda r: not is_structural(r["criterion"])
         and r.get("layer") == "report"),
    ):
        sub = [r for r in zeros if sel(r)]
        if not sub:
            print(f"[fail] {name}: 0 rows; refusing to report shares", file=sys.stderr)
            return 3
        c = collections.Counter(bucket(r.get("reason", "")) for r in sub)
        withlit = sum(1 for r in sub if has_literal(r["criterion"]))
        out["groups"][name] = {"n": len(sub), "buckets": dict(c),
                               "criteria_with_quoted_literal": withlit}
        print(f"--- {name}  n={len(sub)}  (criteria quoting a literal: {withlit} "
              f"= {withlit/len(sub):.1%})")
        for k, v in c.most_common():
            print(f"      {k:<14} {v:<5} {v/len(sub):6.1%}")
        print(f"      examples ({min(args.examples, len(sub))} of {len(sub)}):")
        for r in sub[: args.examples]:
            crit = re.sub(r"\s+", " ", r["criterion"])[:160]
            why = re.sub(r"\s+", " ", r.get("reason", ""))[:200]
            print(f"        idx{r['idx']:<4} {r['dim']:<12} [{bucket(r.get('reason',''))}]")
            print(f"          crit: {crit}")
            print(f"          why : {why}")

    if args.json_out:
        json.dump(out, open(args.json_out, "w"), ensure_ascii=False, indent=1)
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
