#!/usr/bin/env python3
"""S3 pre-registration: the D1 "evidence-delivery guarantee".

What this is
------------
The FREE half of the user-approved S3 path (m00141).  It pins D1 to a
definition, freezes the design and sizes the arm with the ledger metric's *own*
noise, BEFORE any run exists.  It never writes into the frozen P3.1 instrument
(`r13_judge_stability.py`) or the frozen P3.1 design (`results/r13_design.json`):
their sha256 is recorded here and asserted on every run, so a later edit is a
build failure rather than a silent drift.

D1, pinned
----------
"evidence-delivery guarantee" is a prior-session label; the string does not
appear in `_analysis/*.md`.  Its measurable target is unambiguous because the
number matches a published one exactly:

  * `_analysis/TRANSFERABLE_OPTIMIZATIONS.md` §9 item 2 ("Build the
    exhaustive-assertion ledger"): the two evidence families *held but not
    written* are `notes_only` 341 + `bodies_only` 282 = **623 criteria**,
    **+0.0662 pooled**;
  * `rubric_loss_ledger_baseline.json` reproduces it: (341 + 282) / 9415
    = **0.06616** — the same ceiling.

So D1 is operationalised as, per task:

    deliv_i = (notes_only_i + bodies_only_i) / scored_i

the share of the task's judge-scored criteria whose distinctive value the agent
*held* (in its notes, or in the bodies it fetched) but never *delivered* into
the report.  Lower is better; the treatment's gain is `deliv_ref - deliv_treat`.
§9 item 3 supplies the mechanism (table shape lost between fetched pages and
notes: 26.0 % of pages carry a markdown table vs 1.9 % of notes) and the
pre-sized headroom (+0.061 lower / +0.065 mid / +0.154 upper).

Metric discipline
-----------------
Cells are the `rubric_loss_ledger.py` cells over criteria the judge scored;
the zero set is `sc <= 0` (score 1 earned / 0 not earned / -1
mentioned-but-BLOCKED), **never** `sc == 0`.  The metric is "judge-free" in the
sense the project means it: the measured quantity is a lexical presence test in
the arm's own artifacts, not the judge's macro total; the judge is needed only
to name which criteria were not earned.

Why the sizing sd is not the judge's sd
---------------------------------------
The handoff prescribed the judge sds (pooled 0.0457, official macro 0.0654).
Those describe the *judge macro*, not this statistic.  Measured here from the
two existing 132-task ledgers, the ledger statistic is about twice as noisy:
per-task sd 0.0965 (baseline) / 0.1040 (p0v2_20), and the paired cross-arm delta
sd is 0.0808.  Sizing with 0.0457 would understate MDD80 by ~1.8x and buy an
underpowered arm — the exact failure A1 exists to prevent.  Both ladders are
printed; the design is sized on the measured ledger sd and says so.

Usage
-----
  s3_delivery_design.py            # verify hashes, print the ladder, freeze
  s3_delivery_design.py --check    # verify + print only, write nothing
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics as st
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
B = os.path.dirname(HERE)

REF_LEDGER = os.path.join(RESULTS, "rubric_loss_ledger_p0v2_20.json")
OTHER_LEDGER = os.path.join(RESULTS, "rubric_loss_ledger_baseline.json")
DESIGN_OUT = os.path.join(RESULTS, "s3_design.json")

# Frozen instruments this design must never mutate.  sha256[:16], recorded at
# freeze time (2026-12-02).
FROZEN = {
    "_analysis/r13_judge_stability.py": "94b872b16ac93e1f",
    "_analysis/results/r13_design.json": "d1cb62a4d996c62b",
    "_analysis/rubric_loss_ledger.py": "41c811b1dfcbce32",
}

# Published constants this design is priced against.
FLOOR = 0.023            # pre-registered floor (r13_design.json)
CEILING = 0.0662         # §9 item 2: 623 / 9415 held-but-not-written, pooled
CEILING_LOWER = 0.061    # §9 item 3 pre-sized band
CEILING_UPPER = 0.154
JUDGE_SD_POOLED = 0.0457   # A3, pooled over criteria (n=39)
JUDGE_SD_MACRO = 0.0654    # A3, official per-task macro (n=39)
Z80 = 2.8016               # MDD80 = Z80 * sd / sqrt(n)
CREDIT_PER_TASK = 142      # measured mean (70-280 band), RUNBOOK §1/§20

PILOT_IDX = [2, 3, 5, 9, 10, 15, 20, 29, 31, 34, 38, 39, 40, 43, 48, 50, 53,
             55, 57, 61, 64, 69, 70, 72, 73, 80, 83, 84, 86, 87, 88, 102, 108,
             110, 117, 119, 122, 127, 128, 132]   # r13_design.json sample


def sha16(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def verify_frozen() -> None:
    for rel, want in FROZEN.items():
        got = sha16(os.path.join(B, rel))
        assert got == want, (
            f"frozen instrument changed: {rel} sha256[:16] {got} != {want}; "
            "a post-hoc question needs its own script (asset B5)"
        )
    print("frozen instruments unchanged (3/3 sha256 match)")


def load_ledger(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def per_task(led: dict) -> Dict[int, dict]:
    return {r["idx"]: r for r in led["per_task"]}


def deliv(row: dict) -> float:
    z = row["scored"]
    if not z:
        return float("nan")
    return (row["ledger"].get("notes_only", 0) + row["ledger"].get("bodies_only", 0)) / z


def bodies_only(row: dict) -> float:
    z = row["scored"]
    if not z:
        return float("nan")
    return row["ledger"].get("bodies_only", 0) / z


def mdd80(sd: float, n: int) -> float:
    return Z80 * sd / math.sqrt(n)


def build() -> dict:
    ref = load_ledger(REF_LEDGER)
    other = load_ledger(OTHER_LEDGER)
    a, b = per_task(ref), per_task(other)
    common = sorted(set(a) & set(b))
    assert len(common) == 132, f"expected 132 paired tasks, got {len(common)}"

    ref_vals = [deliv(a[i]) for i in common]
    oth_vals = [deliv(b[i]) for i in common]
    sd_ref, sd_oth = st.stdev(ref_vals), st.stdev(oth_vals)
    sd_paired = st.stdev([x - y for x, y in zip(ref_vals, oth_vals)])
    sd_null = math.sqrt(2.0) * sd_ref

    n = len(common)
    ladder = {
        "n": n,
        "sd_ledger_paired_measured": round(sd_paired, 4),
        "sd_ledger_null_conservative": round(sd_null, 4),
        "sd_ledger_per_arm_ref": round(sd_ref, 4),
        "sd_ledger_per_arm_other": round(sd_oth, 4),
        "mdd80_ledger_paired": round(mdd80(sd_paired, n), 4),
        "mdd80_ledger_null": round(mdd80(sd_null, n), 4),
        "mdd80_judge_pooled_0.0457": round(mdd80(JUDGE_SD_POOLED, n), 4),
        "mdd80_judge_macro_0.0654": round(mdd80(JUDGE_SD_MACRO, n), 4),
        "tier_n": {
            str(k): {
                "mdd80_ledger_paired": round(mdd80(sd_paired, k), 4),
                "mdd80_ledger_null": round(mdd80(sd_null, k), 4),
                "credits_at_142_per_task": k * CREDIT_PER_TASK,
            }
            for k in (6, 12, 39, 132)
        },
    }

    return {
        "experiment": "S3 evidence-delivery guarantee (D1), measured judge-free",
        "question": (
            "Does an end-to-end evidence-delivery guarantee reduce the per-task share of "
            "judge-scored criteria whose distinctive value the agent held (notes or fetched "
            "bodies) but never delivered into the report?"
        ),
        "pre_registered": "2026-12-02 (design frozen before the treatment arm existed)",
        "d1_definition": {
            "label_origin": (
                "prior-session label; 'evidence-delivery' appears in no _analysis/*.md file. "
                "The only literal 'D1' hit is an unrelated report_tool.py bullet at "
                "_analysis/R1_experiment_log.md:248."
            ),
            "pinned_to": (
                "_analysis/TRANSFERABLE_OPTIMIZATIONS.md §9 item 2 (exhaustive-assertion "
                "ledger family), with item 3 as the mechanism"
            ),
            "evidence": (
                "notes_only 341 + bodies_only 282 = 623 criteria of 9415 scored = 0.0662 pooled; "
                "reproduced here as %.4f from rubric_loss_ledger_baseline.json"
                % ((b and (other['tally']['notes_only'] + other['tally']['bodies_only'])
                    / other['total_scored']) or 0.0)
            ),
            "operational_definition": (
                "per task i: deliv_i = (notes_only_i + bodies_only_i) / scored_i, over criteria "
                "with sc <= 0 (never restricted to sc == 0); cells as built by "
                "_analysis/rubric_loss_ledger.py"
            ),
        },
        "frozen_instruments": {rel: {"sha256_16": h} for rel, h in FROZEN.items()},
        "reference": {
            "label": "p0v2_20",
            "ledger": REF_LEDGER,
            "runs": ref["runs"],
            "result": ref["result"],
            "why": (
                "same 132-task population, workdirs complete on disk, already judged and "
                "ledgered; the treatment is p0v2_20 plus the delivery guarantee, so the pair "
                "isolates the one mechanism (asset A4)"
            ),
        },
        "treatment": {
            "label": "s3_delivery",
            "mechanism": (
                "report-stage evidence-delivery guarantee: the writer's payload is augmented "
                "with a deterministic appendix built from (a) every numeric markdown-table row "
                "in the arm's own fetched bodies, with its source URL, and (b) the arm's notes; "
                "the writer must emit an explicit assertion sentence for every value in the "
                "appendix.  Carries table shape end-to-end instead of trusting the note step to "
                "keep it (TRANSFERABLE_OPTIMIZATIONS.md §9 item 3: 26.0% of fetched pages carry "
                "a markdown table vs 1.9% of notes)."
            ),
            "execution": (
                "reporter_only replay on the frozen p0v2_20 workdirs (bodies already on disk): "
                "Tavily spend 0.  A fresh searching arm would re-introduce provenance variance "
                "the lever does not target."
            ),
            "forbidden": "never feed the rubric to the writer",
        },
        "sample": {
            "n": n,
            "unit": "task index (1-based), paired",
            "idx": common,
            "full_set": True,
            "pilot_alternative": {
                "n": 39,
                "seed": 20261202,
                "idx": PILOT_IDX,
                "note": (
                    "recorded for reference only; substituting it requires a re-freeze. "
                    "At n=39 the ledger MDD80 is ~0.036 (paired) / ~0.061 (conservative), "
                    "above the 0.023 floor, so a 39-task arm would violate asset A1's gate"
                ),
            },
        },
        "statistic": {
            "per_task_gain": "gain_i = deliv_i(reference) - deliv_i(treatment); positive = better delivery",
            "effect": "mean(gain_i) over the paired sample, with a paired-t 95% CI",
            "primary": "held-but-undelivered share = (notes_only + bodies_only) / scored",
            "mechanistic_secondary": "bodies_only / scored (did the appendix carry the table shape)",
            "guard": "earned share = earned / scored must not fall (delivery must not cost credit)",
            "cell_rule": "zero set is sc <= 0, never sc == 0",
        },
        "power": ladder,
        "decision_rule": {
            "floor": FLOOR,
            "ceiling": CEILING,
            "ceiling_band_from_item_3": [CEILING_LOWER, CEILING_UPPER],
            "sized_on": "sd_ledger_paired_measured (%s)" % ladder["sd_ledger_paired_measured"],
            "not_sized_on": (
                "judge sds 0.0457 pooled / 0.0654 macro; they understate this statistic's "
                "MDD80 by ~1.8x and would buy an underpowered arm"
            ),
            "ge_ceiling": "delivery_guarantee_at_ceiling (falsifies 'not worth the cost')",
            "between_floor_and_ceiling": "delivery_guarantee_sized (partial realisation)",
            "le_floor": "delivery_guarantee_not_detected -> retract the D1 lever",
            "mdd80_gate": "no positive claim below MDD80; CI excluding zero is necessary, not sufficient",
            "guard_failed": "delivery_guarantee_net_negative if earned share falls",
        },
        "pricing": {
            "replay_0_tavily": {"tavily_credits": 0, "note": "writer + judge model calls only; the D1 lever is handoff shape, not provenance"},
            "fresh_generation_132": {
                "per_task_credits": CREDIT_PER_TASK,
                "estimated_credits": 132 * CREDIT_PER_TASK,
                "planning_band": [132 * 80, 132 * 165],
                "note": "the band RUNBOOK §1/§9 uses for a 132-task arm at 6 workers",
            },
            "budget_remaining": 26107,
        },
    }


def show(design: dict) -> None:
    p = design["power"]
    print("\n--- S3 sizing (ledger statistic, not the judge macro) ---")
    print(f"paired tasks                        {p['n']}")
    print(f"per-task deliv sd (p0v2_20)         {p['sd_ledger_per_arm_ref']}")
    print(f"paired cross-arm delta sd (measured){p['sd_ledger_paired_measured']}")
    print(f"null paired sd (sqrt2*sd_task)      {p['sd_ledger_null_conservative']}")
    print(f"MDD80 ledger, paired sd             {p['mdd80_ledger_paired']}")
    print(f"MDD80 ledger, conservative null sd  {p['mdd80_ledger_null']}")
    print(f"MDD80 judge pooled 0.0457           {p['mdd80_judge_pooled_0.0457']}")
    print(f"MDD80 judge macro 0.0654            {p['mdd80_judge_macro_0.0654']}")
    print(f"floor / ceiling                     {FLOOR} / {CEILING}")
    print("--- n ladder ---")
    for k, v in p["tier_n"].items():
        print(f"  n={k:>3}  MDD80 {v['mdd80_ledger_paired']:.4f} (paired) "
              f"{v['mdd80_ledger_null']:.4f} (conservative)  "
              f"{v['credits_at_142_per_task']:,} credits @142/task")
    pr = design["pricing"]
    print("--- pricing ---")
    print(f"  replay on frozen bodies : {pr['replay_0_tavily']['tavily_credits']} Tavily credits")
    print(f"  fresh 132-task arm      : ~{pr['fresh_generation_132']['estimated_credits']:,} credits "
          f"(band {pr['fresh_generation_132']['planning_band'][0]:,}-"
          f"{pr['fresh_generation_132']['planning_band'][1]:,}); budget {pr['budget_remaining']:,}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify and print only; write nothing")
    args = ap.parse_args()
    verify_frozen()
    design = build()
    show(design)
    if args.check:
        print("\n--check: nothing written")
        return 0
    with open(DESIGN_OUT, "w", encoding="utf-8") as fh:
        json.dump(design, fh, ensure_ascii=False, indent=2)
    print(f"\nfroze {DESIGN_OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
