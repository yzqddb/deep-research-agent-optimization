#!/usr/bin/env python3
"""S3 amendment A1: record the free pre-flight and fix the reference arm.

Why this file exists
--------------------
`s3_delivery_design.py` froze the S3 design (`results/s3_design.json`) with the
*shipped* p0v2_20 reports as the reference.  Two things were still unresolved
when it was frozen, and both are settled here, offline and before any run:

  1. REFERENCE.  The treatment is a *replay* of the writer.  Comparing a replay
     against shipped reports confounds the treatment with replay variance, which
     is the exact structure F1 used correctly (two replays, same workdirs).  So
     the reference becomes a control replay (`ms-agent-s3c`, the unpatched r11
     writer) and the shipped arm demotes to a sanity reference.

  2. REACH.  The treatment can only deliver what its appendix actually contains.
     `s3_appendix_preflight.py` measured, per cap, how many of the p0v2_20
     held-but-undelivered criteria the appendix's rows even *mention*, so the
     ceiling of the whole lever is known before a single writer call is paid for.
     That ceiling is compared here against the pre-registered floor.

Nothing in this file loosens the frozen design: the statistic, the cell rule
(`sc <= 0`, never `sc == 0`), the floor 0.023 and the ceiling 0.0662 are carried
over verbatim.  A1 only adds the reference fix and the measured reach.

Read-only w.r.t. the frozen instruments; writes only `results/s3_design_v2.json`.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
B = os.path.dirname(HERE)

V1 = os.path.join(RESULTS, "s3_design.json")
PREFLIGHT = os.path.join(RESULTS, "s3_preflight.json")
OUT = os.path.join(RESULTS, "s3_design_v2.json")

FROZEN_INSTRUMENTS = {
    "_analysis/r13_judge_stability.py": "94b872b16ac93e1f",
    "_analysis/results/r13_design.json": "d1cb62a4d996c62b",
    "_analysis/rubric_loss_ledger.py": "41c811b1dfcbce32",
}

FLOOR = 0.023          # pre-registered detection floor (assets A1/A2)
CEILING = 0.0662       # pre-registered effect ceiling (the 623-criterion pool)
Z80 = 2.8016
TREATMENT_ARM = "ms-agent-s3"
CONTROL_ARM = "ms-agent-s3c"
ROUND_BUDGET_V1 = 48
ROUND_BUDGET_V2 = 72


def sha16(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def rel(path: str) -> str:
    return os.path.relpath(path, B).replace(os.sep, "/")


def main() -> int:
    # ---- instruments and the v1 pre-registration are immutable ------------
    bad = []
    for name, want in FROZEN_INSTRUMENTS.items():
        got = sha16(os.path.join(B, name))
        if got != want:
            bad.append(f"{name}: {got} != {want}")
    if bad:
        print("REFUSING: frozen instrument changed")
        for b in bad:
            print("  " + b)
        return 2
    print(f"frozen instruments unchanged ({len(FROZEN_INSTRUMENTS)}/3 sha256 match)")

    v1 = json.load(open(V1, encoding="utf-8"))
    v1_sha = sha16(V1)
    print(f"amends {rel(V1)} (sha256[:16] {v1_sha})")

    if not os.path.exists(PREFLIGHT):
        print("REFUSING: run s3_appendix_preflight.py first")
        return 2
    pf = json.load(open(PREFLIGHT, encoding="utf-8"))
    caps: Dict[str, dict] = pf["caps"]

    # ---- reach: the ceiling of the lever, per appendix cap ----------------
    # The incremental content of the treatment over the control replay is exactly
    # the [body] appendix: both arms run r11's notes-derived batched worklist.
    # So the ceiling on the pre-registered statistic is
    #     (bodies_only criteria the appendix text even MENTIONS) / 9415 scored
    # and "mentions" uses the ledger's own presence rule, which is an ANY-token
    # test (`R.present` = any variant of any distinctive token present).  It is
    # therefore an upper bound, not a conservative one.
    reach = {}
    for key, c in caps.items():
        lb, nb = c["bodies_only"]
        ln, nn = c["notes_only"]
        ceiling = lb / 9415.0
        reach[key] = {
            "bodies_only_covered": [lb, nb],
            "notes_only_covered": [ln, nn],
            "incremental_ceiling": round(ceiling, 4),
            "clears_floor": ceiling >= FLOOR,
            "note": ("bodies_only only: the notes_only column is shared by both "
                     "arms and is not part of the treatment"),
        }
    feasible_caps: List[str] = [k for k, v in reach.items() if v["clears_floor"]]
    print("\nappendix cap vs the pre-registered floor 0.023 (incremental ceiling):")
    for key in ["12", "24", "36", "48", "60", "96", "all"]:
        if key not in reach:
            continue
        r = reach[key]
        flag = "CLEARS" if r["clears_floor"] else "below "
        print(f"  cap {key:>4}  {r['incremental_ceiling']:.4f}  {flag}"
              f"   (mentions {r['bodies_only_covered'][0]}/"
              f"{r['bodies_only_covered'][1]} of the bodies_only loss)")

    # the cap the frozen treatment code actually ships
    shipped_cap = None
    src = open(os.path.join(B, TREATMENT_ARM,
                            "projects/deep_research/v2/tools/report_tool.py"),
               encoding="utf-8").read()
    for line in src.splitlines():
        if line.startswith("DELIVERY_APPENDIX_MAX"):
            m = re.search(r"\d+", line.split("=")[1])
            shipped_cap = int(m.group(0)) if m else None
    shipped = reach.get(str(shipped_cap), {})
    print(f"\nshipped appendix cap {shipped_cap} -> incremental ceiling "
          f"{shipped.get('incremental_ceiling')}  clears_floor="
          f"{shipped.get('clears_floor')}")

    verdict = ("treatable" if feasible_caps else "underpowered_by_construction")
    print(f"\nverdict: {verdict}  (caps clearing the floor: {feasible_caps or 'none'})")

    design = {
        "experiment": v1["experiment"],
        "amendment": "A1 (2026-12-02): record the free pre-flight, fix the reference",
        "amends": {"design": rel(V1), "sha16": v1_sha},
        "question": v1["question"],
        "pre_registered": v1["pre_registered"],
        "d1_definition": v1["d1_definition"],
        "frozen_instruments": FROZEN_INSTRUMENTS,
        "reference": {
            "label": "s3c_control_replay",
            "arm": CONTROL_ARM,
            "code": f"{CONTROL_ARM}/projects/deep_research/v2/tools/report_tool.py",
            "config": f"{CONTROL_ARM}/projects/deep_research/v2/reporter_only.yaml",
            "why": ("a replay treatment must be differenced against a replay "
                    "reference on the SAME frozen workdirs; the shipped arm was "
                    "produced by the full agent protocol, so its reports differ "
                    "from a writer-only replay for reasons unrelated to the "
                    "appendix (this is F1's structure)"),
            "same_workdirs_as_treatment": True,
        },
        "sanity_reference": {
            "label": "p0v2_20_shipped",
            "ledger": v1["reference"]["ledger"],
            "why": ("reported alongside as the shipped-protocol level; not the "
                    "differencing base"),
        },
        "treatment": dict(v1["treatment"], arm=TREATMENT_ARM,
                          report_tool_sha16=sha16(os.path.join(
                              B, TREATMENT_ARM,
                              "projects/deep_research/v2/tools/report_tool.py"))),
        "round_budget": {
            "v1_reporter_only_max_chat_round": ROUND_BUDGET_V1,
            "v2_reporter_only_max_chat_round": ROUND_BUDGET_V2,
            "applies_to": [TREATMENT_ARM, CONTROL_ARM],
            "why": ("the appendix adds up to appendix_cap/6 worklist batches to "
                    "the same 48-round budget; raising it in BOTH arms keeps the "
                    "comparison paired and stops the treatment from starving"),
        },
        "appendix_cap": {
            "shipped": shipped_cap,
            "shipped_incremental_ceiling": shipped.get("incremental_ceiling"),
            "shipped_clears_floor": shipped.get("clears_floor"),
            "clearing_caps": feasible_caps,
        },
        "reach": reach,
        "preflight_source": {"path": rel(PREFLIGHT),
                             "sha16": sha16(PREFLIGHT),
                             "tasks": pf.get("tasks"),
                             "cap_table_source": rel(PREFLIGHT)},
        "preflight_verdict": verdict,
        "sample": v1["sample"],
        "statistic": v1["statistic"],
        "power": v1["power"],
        "decision_rule": dict(v1["decision_rule"], preflight_gate=(
            "if no appendix cap whose pooled ceiling clears the pre-registered "
            "floor 0.023 exists, the lever cannot satisfy this design and the "
            "honest outcome is the recorded falsification, not a paid run")),
        "pricing": v1["pricing"],
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(design, fh, ensure_ascii=False, indent=2)
    print(f"\nwrote {rel(OUT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
