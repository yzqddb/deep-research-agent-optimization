"""P3.1 follow-up (POST-HOC, not pre-registered): which estimator, and how noisy?

RUNBOOK §86/§87.  `r13_judge_stability.py` is the **pre-registered** P3.1
instrument and is deliberately left untouched: it measures the run-to-run sd of
the statistic the project actually computes, `arm_verdicts.macro_for` -- which
despite its name returns a POOLED per-task rate (sum of hits / sum of criteria),
not the official per-task macro average.

This script only answers the follow-up question:

    how much of the published "judge noise sd" depends on the estimator?

It recomputes, on the SAME 39 paired reports (same seed / same sample derivation,
reused from the pre-registered module):

  * pooled estimator (what `macro_for` returns)             -> the P3.1 number
  * official per-task-macro (mean of the 3 dimension rates) -> the metric the
    benchmark itself publishes
  * each dimension's own paired statistics
  * the criterion-level flip rate and its clustering across tasks
  * the chi-square 95% CI of each sd, to show why the old n=9 figure (0.0282)
    is superseded rather than "sampling noise"

Writes `results/r13_noise_estimators.json`.

Usage:
  "$B/ms-agent/venv/bin/python" _analysis/r13_noise_estimators.py
"""
from __future__ import annotations

import json
import os
import sys
from statistics import stdev
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm_verdicts as av            # noqa: E402
import r13_judge_stability as r13    # noqa: E402  (pre-registered sample + loader)

RES = os.path.join(HERE, "results")
DIMS: Tuple[str, ...] = r13.DIMS

# chi-square quantiles, hard-coded so the script needs no scipy.
# 0.975 / 0.025 quantiles: df=8 -> (2.1797, 17.5345); df=38 -> (22.878, 56.8955)
CHI2_Q975 = {8: 2.1797, 38: 22.878}
CHI2_Q025 = {8: 17.5345, 38: 56.8955}

OLD_N9_SD = 0.0282   # the superseded figure quoted throughout the docs


def sd_ci(sd: float, df: int) -> List[float]:
    """95% CI for an sd estimated from `df` degrees of freedom."""
    return [sd * (df / CHI2_Q025[df]) ** 0.5,
            sd * (df / CHI2_Q975[df]) ** 0.5]


def per_task(entry: dict) -> Tuple[float, float, Dict[str, Tuple[int, int]]]:
    """-> (pooled_rate, official_macro_rate, {dim: (hits, n)})."""
    scores = (entry.get("result") or {}).get("scores") or {}
    pooled_h = pooled_n = 0
    dim_rates: List[float] = []
    counts: Dict[str, Tuple[int, int]] = {}
    for d in DIMS:
        items = scores.get(d) or {}
        h = n = 0
        for crit in items.values():
            n += 1
            if isinstance(crit, dict) and crit.get("score") == 1:
                h += 1
        counts[d] = (h, n)
        pooled_h += h
        pooled_n += n
        if n:
            dim_rates.append(h / n)
    pooled = pooled_h / pooled_n if pooled_n else 0.0
    official = sum(dim_rates) / len(dim_rates) if dim_rates else 0.0
    return pooled, official, counts


def paired_stats(deltas: List[float], exact: int) -> dict:
    n = len(deltas)
    sd = stdev(deltas) if n >= 2 else None
    return {
        "n": n,
        "mean_delta": sum(deltas) / n if n else None,
        "sd": sd,
        "sd_ci95": sd_ci(sd, n - 1) if sd is not None and (n - 1) in CHI2_Q975 else None,
        "exact_n": exact,
        "exact": exact / n if n else None,
        "max_abs_delta": max((abs(d) for d in deltas), default=None),
    }


def main() -> int:
    os.makedirs(RES, exist_ok=True)
    files = av.result_files()
    sample = r13._sample_idx()

    design_path = os.path.join(RES, "r13_design.json")
    design = {}
    if os.path.exists(design_path):
        with open(design_path, encoding="utf-8") as fh:
            design = json.load(fh)

    run1 = r13.load_ok(files[r13.RUN1_LABEL])
    run2 = r13.load_ok(files.get(r13.RUN2_LABEL, ""))

    pairs = [i for i in sample if i in run1 and i in run2]

    pooled_d: List[float] = []
    official_d: List[float] = []
    pooled_exact = official_exact = 0
    dim_d: Dict[str, List[float]] = {d: [] for d in DIMS}
    dim_exact: Dict[str, int] = {d: 0 for d in DIMS}
    dim_counts: Dict[str, List[Tuple[int, int]]] = {d: [] for d in DIMS}
    flips = {d: 0 for d in DIMS}
    crit_n = {d: 0 for d in DIMS}
    flips_per_task: List[int] = []

    for i in pairs:
        p1, o1, c1 = per_task(run1[i])
        p2, o2, c2 = per_task(run2[i])
        pooled_d.append(p2 - p1)
        official_d.append(o2 - o1)
        if p1 == p2:
            pooled_exact += 1
        if o1 == o2:
            official_exact += 1
        task_flips = 0
        for d in DIMS:
            h1, n1 = c1[d]
            h2, n2 = c2[d]
            if n1:
                dim_d[d].append(h2 / n2 - h1 / n1)
                dim_counts[d].append((h1, n1))
                if h1 / n1 == h2 / n2:
                    dim_exact[d] += 1
        scores1 = (run1[i].get("result") or {}).get("scores") or {}
        scores2 = (run2[i].get("result") or {}).get("scores") or {}
        for d in DIMS:
            s1 = scores1.get(d) or {}
            s2 = scores2.get(d) or {}
            for crit, v1 in s1.items():
                crit_n[d] += 1
                s1v = v1.get("score") if isinstance(v1, dict) else v1
                v2 = s2.get(crit)
                s2v = v2.get("score") if isinstance(v2, dict) else v2
                if s1v != s2v:
                    flips[d] += 1
                    task_flips += 1
        flips_per_task.append(task_flips)

    total_crit = sum(crit_n.values())
    total_flips = sum(flips.values())
    mean_flips = sum(flips_per_task) / len(flips_per_task) if flips_per_task else 0.0
    var_flips = stdev(flips_per_task) ** 2 if len(flips_per_task) >= 2 else None
    ranked = sorted(flips_per_task, reverse=True)

    def share(k: int) -> float:
        return sum(ranked[:k]) / total_flips if total_flips else 0.0

    pooled_stats = paired_stats(pooled_d, pooled_exact)
    official_stats = paired_stats(official_d, official_exact)

    out = {
        "experiment": "P3.1 follow-up: judge-noise estimators (POST-HOC)",
        "post_hoc": True,
        "note": ("Not pre-registered. r13_judge_stability.py and the P3.1 design in "
                 "r13_design.json are unchanged; this only decomposes the same paired "
                 "sample by estimator."),
        "pre_registered_instrument": "r13_judge_stability.py",
        "run1_label": r13.RUN1_LABEL,
        "run2_label": r13.RUN2_LABEL,
        "sample_n": r13.N_SAMPLE,
        "sample_seed": r13.SEED,
        "sample_matches_design": bool(
            design.get("sample", {}).get("idx") == sample),
        "paired_n": len(pairs),
        "pooled": pooled_stats,
        "official_macro": official_stats,
        "per_dimension": {
            d: dict(paired_stats(dim_d[d], dim_exact[d]),
                    criteria_total=sum(n for _, n in dim_counts[d]),
                    criteria_per_task=(sum(n for _, n in dim_counts[d])
                                       / len(dim_counts[d]) if dim_counts[d] else None))
            for d in DIMS
        },
        "criterion_flips": {
            "total_criteria": total_crit,
            "flips": total_flips,
            "rate": total_flips / total_crit if total_crit else None,
            "by_dim": {d: {"criteria": crit_n[d], "flips": flips[d],
                           "rate": flips[d] / crit_n[d] if crit_n[d] else None}
                       for d in DIMS},
        },
        "task_clustering": {
            "mean_flips": mean_flips,
            "var_flips": var_flips,
            "poisson_var": mean_flips,
            "binomial_var": (mean_flips * (1 - total_flips / total_crit)
                             if total_crit else None),
            "overdispersion_poisson": ((var_flips / mean_flips)
                                       if var_flips and mean_flips else None),
            "overdispersion_binomial": ((var_flips / (mean_flips * (1 - total_flips / total_crit)))
                                        if var_flips and mean_flips and total_crit else None),
            "worst5_share": share(5),
            "worst10_share": share(10),
            "zero_flip_tasks": sum(1 for f in flips_per_task if f == 0),
            "max_flips": max(flips_per_task, default=0),
        },
        "superseded": {
            "figure": OLD_N9_SD,
            "n": 9,
            "sd_ci95": sd_ci(OLD_N9_SD, 8),
            "reason": ("the n=39 estimate's 95% CI excludes this point value; the n=9 "
                       "estimate's own CI is very wide and its estimator was never recorded"),
        },
    }

    out_path = os.path.join(RES, "r13_noise_estimators.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)

    print(f"wrote {out_path}")
    print(json.dumps({k: out[k] for k in
                      ("paired_n", "pooled", "official_macro", "criterion_flips",
                       "task_clustering", "superseded")},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
