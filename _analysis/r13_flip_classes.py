#!/usr/bin/env python3
"""Post-hoc screen: which criterion phrasings does the judge score UNSTABLY?

NOT part of the frozen P3.1 design (see results/r13_design.json).  It re-uses the
pre-registered sample and loader and asks a NEW question of the same data:

    are the 184 criterion-level flips spread evenly, or concentrated in
    identifiable *criterion classes*?

If they concentrate, the finding turns into non-task-specific rubric-authoring
guidance (a transferable asset).  If they do not, it hardens the reading that the
judge's residual instability is task-idiosyncratic and therefore a floor.

CAVEAT - READ THIS BEFORE QUOTING ANY NUMBER.  This is HYPOTHESIS-GENERATING ONLY.
In P1/§85 a regex labeller agreed with hand labels only 20.0% of the time (24/120),
so a regex class split is a screening device, not a measurement.  The purpose here
is solely to decide whether a hand-labelled confirmation study is worth
pre-registering.

Artifact: results/r13_flip_classes.json
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm_verdicts as av            # noqa: E402
import r13_judge_stability as r13    # noqa: E402  (pre-registered sample + loader)

RES = os.path.join(HERE, "results")
DIMS: Tuple[str, ...] = r13.DIMS
OUT = os.path.join(RES, "r13_flip_classes.json")

# Independent binary flags; a criterion may carry several.  Deliberately broad -
# this is a screen, and the classes overlap.
CLASSES: List[Tuple[str, str]] = [
    ("structural", r"必须|恰好|至少|至多|exactly|列|行|表格|编号|标题|两部分"),
    ("enumeration", r"列出|列举|清单|包含以下|enumerate|list the|at least|at most"),
    ("entity_name", r"名称|命名为|称为|叫做|名字|name of|named|标题为|title of"),
    ("numeric", r"\d"),
    ("unit_percent", r"%|百分比|percent"),
    ("temporal", r"年份|日期|季度|期间|年度|\b(19|20)\d{2}\b|year|month|quarter"),
    ("comparison", r"高于|低于|大于|小于|超过|相比|对比|最多|最少"
                   r"|more than|less than|higher|lower|compared"),
    ("attribution", r"引用|来源|注明|出处|cite|source"),
    ("negation", r"不包括|除外|不得|not |except|without"),
    ("conjunction", r"并且|同时|以及|，.*，"),
    ("question_form", r"\?|？|是否|whether"),
]
COMPILED: List[Tuple[str, "re.Pattern[str]"]] = [(n, re.compile(p, re.I)) for n, p in CLASSES]


def load_pairs() -> Tuple[Dict[int, dict], Dict[int, dict], List[int]]:
    files = av.result_files()
    run1 = r13.load_ok(files[r13.RUN1_LABEL])
    run2 = r13.load_ok(files[r13.RUN2_LABEL])
    return run1, run2, r13._sample_idx()


def two_prop_z(f1: int, n1: int, f2: int, n2: int) -> float:
    if n1 == 0 or n2 == 0:
        return 0.0
    p1, p2 = f1 / n1, f2 / n2
    p = (f1 + f2) / (n1 + n2)
    se = math.sqrt(p * (1.0 - p) * (1.0 / n1 + 1.0 / n2))
    return 0.0 if se == 0 else (p1 - p2) / se


def main() -> int:
    run1, run2, sample = load_pairs()
    paired = [i for i in sample if i in run1 and i in run2]
    # House semantics (see r13_noise_estimators.py): the design check compares the
    # RECOMPUTED sample list to r13_design.json, not the paired subset -- one design
    # idx can legitimately be absent from a run, which is why paired_n < design n.
    design_path = os.path.join(RES, "r13_design.json")
    design = json.load(open(design_path, encoding="utf-8")) if os.path.exists(design_path) else {}
    design_idx = list((design.get("sample") or {}).get("idx") or [])

    rows: List[dict] = []
    other_scores = 0
    for idx in paired:
        s1 = ((run1[idx].get("result") or {}).get("scores") or {})
        s2 = ((run2[idx].get("result") or {}).get("scores") or {})
        for dim in DIMS:
            d1, d2 = s1.get(dim) or {}, s2.get(dim) or {}
            for text, c1 in d1.items():
                c2 = d2.get(text)
                if not isinstance(c1, dict) or not isinstance(c2, dict):
                    continue
                a, b = c1.get("score"), c2.get("score")
                if a is None or b is None:
                    other_scores += 1
                    continue
                rows.append({
                    "idx": idx, "dim": dim, "text": text,
                    "s1": a, "s2": b, "flip": a != b,
                    "flags": {n: bool(rx.search(text)) for n, rx in COMPILED},
                    "r1_reason": len(str(c1.get("reason") or "")),
                    "r1_evidence": len(str(c1.get("evidence") or "")),
                })

    n_crit = len(rows)
    flips = sum(1 for r in rows if r["flip"])
    to0 = sum(1 for r in rows if r["s1"] == 1 and r["s2"] == 0)
    to1 = sum(1 for r in rows if r["s1"] == 0 and r["s2"] == 1)
    # The judge has THREE verdict values: 1 = earned, 0 = not earned, and
    # -1 = the item IS mentioned but its supporting sentence cites a BLOCKED
    # reference (run_evaluation.py:75; aggregate_scores.py:39 counts it "blocked").
    # Only 1 counts as earned, so 0<->-1 transitions do not move the score while
    # 1<->-1 transitions do.  The three flip definitions below are therefore not
    # interchangeable and must be quoted explicitly.
    transitions: Dict[str, int] = {}
    for r in rows:
        k = f"{r['s1']}->{r['s2']}"
        transitions[k] = transitions.get(k, 0) + 1
    score_moving = sum(1 for r in rows if (r["s1"] == 1) != (r["s2"] == 1))
    blocked = sum(1 for r in rows if r["s1"] == -1 or r["s2"] == -1)

    base_rate = (flips / n_crit) if n_crit else 0.0
    classes = {}
    for name, _ in CLASSES:
        sub = [r for r in rows if r["flags"][name]]
        comp = [r for r in rows if not r["flags"][name]]
        f1 = sum(1 for r in sub if r["flip"])
        f2 = sum(1 for r in comp if r["flip"])
        exp = len(sub) * base_rate
        exc = f1 - exp
        classes[name] = {
            "n": len(sub), "flips": f1,
            "rate": round(f1 / len(sub), 4) if sub else None,
            "complement_n": len(comp), "complement_rate": round(f2 / len(comp), 4) if comp else None,
            "ratio": round((f1 / len(sub)) / (f2 / len(comp)), 3) if sub and comp and f2 else None,
            "z": round(two_prop_z(f1, len(sub), f2, len(comp)), 2),
            # DERIVED at the any-verdict-change base rate: how many flips this class
            # would hold if it were no more unstable than the corpus, and the surplus.
            "expected_flips": round(exp, 2),
            "excess_flips": round(exc, 2),
            "share_of_all_flips": round(exc / flips, 4) if flips else None,
        }

    # Classes the corpus itself marks as unstable (z >= 2.0).  The overlap between
    # classes is why these excess counts must NOT be summed over all eleven.
    UNSTABLE_Z = 2.0
    unstable_classes = sorted(
        n for n, _ in CLASSES if (classes[n]["z"] or 0.0) >= UNSTABLE_Z)
    explained_excess = sum(classes[n]["flips"] - classes[n]["n"] * base_rate
                           for n in unstable_classes)

    by_dim = {}
    for dim in DIMS:
        sub = [r for r in rows if r["dim"] == dim]
        f = sum(1 for r in sub if r["flip"])
        by_dim[dim] = {"n": len(sub), "flips": f,
                       "rate": round(f / len(sub), 4) if sub else None}

    struct_within_dim = {}
    for dim in DIMS:
        for label, want in (("structural", True), ("non_structural", False)):
            sub = [r for r in rows if r["dim"] == dim and r["flags"]["structural"] is want]
            f = sum(1 for r in sub if r["flip"])
            struct_within_dim.setdefault(dim, {})[label] = {
                "n": len(sub), "flips": f,
                "rate": round(f / len(sub), 4) if sub else None}

    def _agg(sel: List[dict]) -> dict:
        if not sel:
            return {"n": 0}
        return {
            "n": len(sel),
            "mean_r1_reason_len": round(sum(r["r1_reason"] for r in sel) / len(sel), 1),
            "mean_r1_evidence_len": round(sum(r["r1_evidence"] for r in sel) / len(sel), 1),
            "empty_r1_evidence_share": round(
                sum(1 for r in sel if r["r1_evidence"] == 0) / len(sel), 4),
            "empty_r1_reason_share": round(
                sum(1 for r in sel if r["r1_reason"] == 0) / len(sel), 4),
        }

    artifact = {
        "post_hoc": True,
        "hypothesis_generating_only": True,
        "caveat": ("regex class split; in P1/§85 a regex labeller agreed with hand "
                   "labels only 20.0% (24/120); screening device, not a measurement"),
        "pre_registered_instrument": "r13_judge_stability.py",
        "sample_matches_design": bool(design_idx and design_idx == list(sample)),
        "design_sample_n": len(sample),
        "design_idx_missing_from_run1": [i for i in sample if i not in run1],
        "design_idx_missing_from_run2": [i for i in sample if i not in run2],
        "paired_n": len(paired),
        "n_criteria": n_crit,
        "verdict_values": ("1 = earned, 0 = not earned, -1 = item mentioned but its "
                           "supporting sentence cites a BLOCKED reference "
                           "(run_evaluation.py:75; aggregate_scores.py:39)"),
        "flips_any_verdict_change": flips,
        "flip_rate_any_verdict_change": round(flips / n_crit, 4) if n_crit else None,
        "flips_score_moving": score_moving,
        "flip_rate_score_moving": round(score_moving / n_crit, 4) if n_crit else None,
        "flips_earned_only_0_1": to0 + to1,
        "flip_rate_earned_only_0_1": round((to0 + to1) / n_crit, 4) if n_crit else None,
        "criteria_involving_blocked_verdict": blocked,
        "verdict_transitions": transitions,
        "flip_direction": {"earned_to_lost_1to0": to0, "lost_to_earned_0to1": to1},
        "rows_skipped_missing_score": other_scores,
        "class_screen_rule": ("expected_flips = n * base_rate at the any-verdict-change rate; "
                              "excess_flips = flips - expected_flips; unstable_classes are "
                              "the classes with z >= 2.0 (classes overlap, so their excess "
                              "counts must not be summed over all eleven)"),
        "unstable_classes": unstable_classes,
        "explained_excess_flips": round(explained_excess, 2),
        "explained_share_of_all_flips": (round(explained_excess / flips, 4) if flips else None),
        "classes": classes,
        "by_dimension": by_dim,
        "structural_within_dimension": struct_within_dim,
        "judge_reasoning": {
            "flipped": _agg([r for r in rows if r["flip"]]),
            "stable": _agg([r for r in rows if not r["flip"]]),
        },
    }
    os.makedirs(RES, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(artifact, fh, indent=1, ensure_ascii=False)

    print(f"paired_n={len(paired)}  n_criteria={n_crit}")
    print(f"  any verdict change : {flips} "
          f"({artifact['flip_rate_any_verdict_change']:.4f})")
    print(f"  score-moving       : {score_moving} "
          f"({artifact['flip_rate_score_moving']:.4f})")
    print(f"  earned-only 0<->1  : {to0 + to1} "
          f"({artifact['flip_rate_earned_only_0_1']:.4f})")
    print(f"  rows touching the -1 blocked-reference verdict: {blocked}"
          f"   transitions {transitions}   skipped {other_scores}")
    print()
    print(f"{'class':<14}{'n':>6}{'flips':>7}{'rate':>9}{'comp_rate':>10}"
          f"{'ratio':>7}{'z':>7}{'expect':>9}{'excess':>8}{'share':>8}")
    for name, _ in sorted(CLASSES, key=lambda kv: -(
            (classes[kv[0]]["rate"] or 0.0))):
        c = classes[name]
        print(f"{name:<14}{c['n']:>6}{c['flips']:>7}{c['rate']:>9.4f}"
              f"{(c['complement_rate'] or 0):>10.4f}"
              f"{(c['ratio'] or 0):>7.2f}{c['z']:>7.2f}"
              f"{c['expected_flips']:>9.2f}{c['excess_flips']:>8.2f}"
              f"{(c['share_of_all_flips'] or 0):>8.4f}")
    print(f"  unstable (z>={UNSTABLE_Z}): {', '.join(unstable_classes)}"
          f" -> {artifact['explained_excess_flips']:.2f} excess flips = "
          f"{artifact['explained_share_of_all_flips']:.4f} of all {flips};"
          f" the remainder is task-idiosyncratic")
    print()
    for dim in DIMS:
        b, w = by_dim[dim], struct_within_dim[dim]
        print(f"{dim:<14}{b['n']:>6}{b['flips']:>7}{b['rate']:>9.4f}   "
              f"structural {w['structural']['rate']} (n={w['structural']['n']})  "
              f"vs non-structural {w['non_structural']['rate']} "
              f"(n={w['non_structural']['n']})")
    print()
    jr = artifact["judge_reasoning"]
    print(f"judge reasoning (run-1)  flipped: {jr['flipped']}")
    print(f"                         stable : {jr['stable']}")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
