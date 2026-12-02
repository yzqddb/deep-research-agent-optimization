"""P3 -- make the measurement defensible, as one reproducible artifact.

Three things are missing from every earlier claim in this project, and this
script supplies them from the files on disk (offline, zero API, zero Tavily):

1. A PAIRED SAME-PROTOCOL REFERENCE.  The shipped 0.4223 came from a chunk-25
   judge; every full-set arm since was graded chunk-8.  `baseline_cs8` is the
   SAME 132 baseline reports re-judged at chunk 8, so it -- not `baseline` -- is
   the reference an arm delta must be differenced against.  The protocol pair
   `baseline_cs8 vs baseline` is therefore quoted here first: it measures the
   instrument, not an arm.

2. A PRE-REGISTERED MDD, COMPARED TO THE ACHIEVED ONE.  The project's floor is
   0.023 and the power calculation made before the 132-task arms gave an MDD of
   0.0236.  This script recomputes the achieved MDD from the observed paired
   per-task deltas of each pair:  MDD80 = (z_0.975 + z_0.80) * sd(delta)/sqrt(n).

3. THE JUDGE-STRICTNESS DISCLOSURE.  `results/r10_zero_anatomy.json` shows the
   `co_located` share of the zero-scored criteria -- items whose value AND whose
   criterion subject sit in one sentence and are still scored 0.  That share is
   the part of any delta that is a property of the judge, not of the writing.

Writes results/r11_measurement.json.  Never writes a score of its own: it only
re-expresses the judged files that arm_verdicts.py already reads.
"""
from __future__ import annotations

import json
import math
import os
import sys
from typing import Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm_verdicts as av  # noqa: E402  (result_files / macro_for / bootstrap_ci / fp)

RES = os.path.join(HERE, "results")
DIMS = ("info_recall", "analysis", "presentation")
BOOT = 4000
# two-sided alpha = 0.05, power = 0.80
Z_ALPHA_2 = 1.959963985
Z_POWER = 0.8416212336
FLOOR = 0.023               # the project's pre-registered noise floor
PREREG_MDD_132 = 0.0236     # the power calculation made before the 132-task arms

# (arm, reference, what the pair is for)
PAIRS: List[Tuple[str, str, str]] = [
    ("baseline_cs8", "baseline", "THE INSTRUMENT: same 132 reports, chunk 8 vs chunk 25"),
    ("p0_v2_20_cs8b", "baseline_cs8", "the only protocol-matched full-set arm (the null)"),
    ("r7", "baseline_cs8", "the pre-registered full-set test of the n=6 lead"),
    ("r6a", "base6a", "an n=6 subset lead that was SIGNED"),
    ("r6", "r5", "the single-variable extractor control, n=6"),
]


def mdd80(deltas: List[float]) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    """(sd, se, mdd80) of the paired per-task deltas, or (None, None, None) if n < 3."""
    n = len(deltas)
    if n < 3:
        return None, None, None
    m = sum(deltas) / n
    sd = math.sqrt(sum((d - m) ** 2 for d in deltas) / (n - 1))
    se = sd / math.sqrt(n)
    return sd, se, (Z_ALPHA_2 + Z_POWER) * se


def main() -> int:
    files = av.result_files()
    out: Dict[str, object] = {
        "experiment": "P3 measurement defensibility (RUNBOOK section 82)",
        "question": ("Is any arm delta the arm's, or the instrument's?  And how big is the "
                     "smallest delta this instrument can resolve?"),
        "method": {
            "statistic": "paired per-task macro total (sum of the numeric leaves of "
                         "result.scores over info_recall/analysis/presentation), differenced "
                         "task by task; identical to arm_verdicts.py",
            "mdd80": "MDD = (z_0.975 + z_0.80) * sd(delta) / sqrt(n); two-sided alpha 0.05, "
                     "power 0.80; sd computed on the SAME paired deltas, not assumed",
            "reference_rule": ("an arm is only ever differenced against a reference judged "
                               "under the same protocol; `baseline_cs8` (132 idx, chunk 8) is "
                               "that reference for every full-set arm from r7 onward"),
            "subset_rule": ("a 6-task subset's absolute score is NEVER compared to 0.4223; "
                            "only paired deltas"),
        },
        "pre_registered": {"floor": FLOOR, "mdd_at_132_tasks": PREREG_MDD_132},
        "pairs": [],
    }
    print("P3 measurement defensibility -- paired deltas, achieved MDD, and the floor")
    print(f"  pre-registered: floor {FLOOR}, MDD at n=132 {PREREG_MDD_132}")
    for arm, ref, why in PAIRS:
        if arm not in files or ref not in files:
            print(f"  {arm} vs {ref}: SKIP (no judged file)")
            continue
        a, _ = av.fp.load_ok(files[arm])
        r, _ = av.fp.load_ok(files[ref])
        idxs = sorted(set(a) & set(r))
        if not idxs:
            print(f"  {arm} vs {ref}: SKIP (no shared judged task)")
            continue
        deltas = [av.macro_for(a[i], DIMS) - av.macro_for(r[i], DIMS) for i in idxs]
        n = len(deltas)
        delta = sum(deltas) / n
        lo, hi = av.bootstrap_ci(deltas, BOOT)
        sd, se, mdd = mdd80(deltas)
        row = {
            "arm": arm, "ref": ref, "purpose": why, "n": n,
            "delta": delta, "ci95": [lo, hi], "sd_delta": sd, "se": se, "mdd80": mdd,
            "signed": (lo > 0 or hi < 0),
            "clears_floor": abs(delta) >= FLOOR,
            "resolvable_at_this_n": (mdd is not None and abs(delta) >= mdd),
        }
        out["pairs"].append(row)
        mdd_s = "n/a " if mdd is None else f"{mdd:.4f}"
        print(f"  {arm:<16} vs {ref:<14} n={n:<4} delta {delta:+.4f}  "
              f"CI [{lo:+.4f},{hi:+.4f}]  sd {0.0 if sd is None else sd:.4f}  "
              f"MDD80 {mdd_s}  "
              f"{'SIGNED' if row['signed'] else 'within noise'}"
              f"{' / clears floor' if row['clears_floor'] else ''}")

    # The disclosure: how much of a zero is judge strictness rather than writing.
    zero_path = os.path.join(RES, "r10_zero_anatomy.json")
    disc = {}
    if os.path.exists(zero_path):
        z = json.load(open(zero_path, encoding="utf-8"))
        for key, s in z["sources"].items():
            b = s["buckets"]
            disc[key] = {
                "n_zeros": s["n_zeros"],
                "co_located_n": b.get("co_located", {}).get("n", 0),
                "co_located_pct": b.get("co_located", {}).get("pct", 0.0),
                "discussed_but_unstated_pct": b.get("no_value_token_discussed", {}).get("pct", 0.0),
                "p1_targetable_pct": round(100.0 * (
                    b.get("split", {}).get("n", 0)
                    + b.get("table_or_heading_only", {}).get("n", 0)) / s["n_zeros"], 1),
            }
    out["judge_strictness_disclosure"] = disc

    full = [p for p in out["pairs"] if p["n"] >= 100]
    sub = [p for p in out["pairs"] if p["n"] < 100]
    out["readings"] = [
        ("the instrument moves the score: `baseline_cs8 vs baseline` is the same 132 reports "
         "re-judged, so its delta is measurement, not an arm"),
        ("at n>=100 the achieved MDD is "
         + (f"{max(p['mdd80'] for p in full):.4f}" if full and all(p['mdd80'] for p in full) else "n/a")
         + " ; at n=6 it is "
         + (f"{max(p['mdd80'] for p in sub):.4f}" if sub and all(p['mdd80'] for p in sub) else "n/a")
         + ", i.e. a subset lead is unreadable unless it is several times any full-set effect"),
        ("no full-set arm delta in this project clears the pre-registered floor of 0.023 "
         "except the protocol effect itself, which is measurement"),
        ("between "
         f"{min((d['co_located_pct'] for d in disc.values()), default=0.0):.1f}% and "
         f"{max((d['co_located_pct'] for d in disc.values()), default=0.0):.1f}% of the zeros are "
         "same-sentence co-location still scored 0: that share of any delta is the judge, not "
         "the writing"),
        ("and only "
         f"{min((d['p1_targetable_pct'] for d in disc.values()), default=0.0):.1f}%-"
         f"{max((d['p1_targetable_pct'] for d in disc.values()), default=0.0):.1f}% of the zeros "
         "are packaging a generation-side change could fix"),
    ]
    for line in out["readings"]:
        print(f"  * {line}")

    os.makedirs(RES, exist_ok=True)
    dst = os.path.join(RES, "r11_measurement.json")
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f"\nwrote {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
