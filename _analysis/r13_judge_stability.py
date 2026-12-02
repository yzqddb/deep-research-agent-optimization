"""P3.1 -- judge self-agreement (run-to-run determinism of the judge).

RUNBOOK §86.  Zero Tavily spend, zero new generation arm: re-judge the SAME
40 sampled baseline reports under the identical protocol and measure how much
the per-task macro total moves between two independent judge runs.  That
run-to-run sd is the *judge noise floor* under which no arm effect can be
claimed.  It is directly comparable to the §77 protocol-pair sd (0.0464, n=132)
and to the project's pre-registered 0.023 floor.

Pre-registered before run-2 exists (design written by this same script as
`results/r13_design.json`; the decision rule below is baked into that file):

  judge_noise_sd >= 0.0464  ->  "indistinguishable_from_judge_noise":
      the §77 protocol effect -0.0123 cannot be separated from judge noise;
      downgrade the "only SIGNED full-set effect is the measurement" claim.
  judge_noise_sd <= 0.023    ->  "judge_quiet":
      the judge is quiet enough that the pre-registered floor, not the judge,
      is the binding limit; the measurement is defensible as-is.
  else                       ->  "disclose_widen":
      requote every arm delta's MDD80 with the judge-noise sd added in
      quadrature, and widen the protocol-effect CI.

Usage:
  "$B/ms-agent/venv/bin/python" _analysis/r13_judge_stability.py
"""
from __future__ import annotations

import json
import os
import random
import sys
from statistics import stdev
from typing import Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm_verdicts as av  # noqa: E402  (find_bench_repo / macro_for / result_files)

BT = av.find_bench_repo()
RES = os.path.join(HERE, "results")
DIMS: Tuple[str, ...] = ("info_recall", "analysis", "presentation")

# ---- Pre-registered constants (baked into results/r13_design.json) ---------
RUN1_LABEL = "baseline_cs8"           # the existing chunk-8 judgement of the 132 reports
RUN2_LABEL = "baseline_cs8_self"      # the re-judgement this experiment adds
N_SAMPLE = 40
SEED = 20261202
MODEL = "gpt-5.6-terra"
CHUNK_SIZE = 8
MAX_WORKERS = 1
FLOOR = 0.023                         # project's pre-registered noise floor
PROTOCOL_SD = 0.0464                  # §77 protocol-pair per-task sd (n=132)


def _sample_idx() -> List[int]:
    rng = random.Random(SEED)
    files = av.result_files()
    path = files[RUN1_LABEL]
    idxs = []
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            try:
                o = json.loads(ln)
            except Exception:
                continue
            if not isinstance(o, dict) or o.get("idx") is None:
                continue
            if _is_error(o):
                continue
            idxs.append(o["idx"])
    return sorted(rng.sample(sorted(idxs), N_SAMPLE))


def _is_error(o: dict) -> bool:
    r = o.get("result")
    return bool(r.get("error")) if isinstance(r, dict) else bool(o.get("error"))


def load_ok(path: str) -> Dict[int, dict]:
    out: Dict[int, dict] = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            try:
                o = json.loads(ln)
            except Exception:
                continue
            if not isinstance(o, dict) or o.get("idx") is None or _is_error(o):
                continue
            out[o["idx"]] = o
    return out


def write_design(sample: List[int]) -> str:
    design = {
        "experiment": "P3.1 judge self-agreement (run-to-run determinism)",
        "question": "Does the judge's per-task macro total move between two "
                    "identical independent runs of the same reports?",
        "pre_registered": "2026-12-02 (design written before run-2 existed)",
        "run1": {"label": RUN1_LABEL,
                 "file": os.path.join(BT, av.PREFIX + RUN1_LABEL + ".jsonl")},
        "run2": {"label": RUN2_LABEL,
                 "file": os.path.join(BT, av.PREFIX + RUN2_LABEL + ".jsonl"),
                 "protocol": {"chunk_size": CHUNK_SIZE,
                              "max_workers": MAX_WORKERS,
                              "model": MODEL}},
        "sample": {"n": N_SAMPLE, "seed": SEED, "idx": sample,
                   "first3": sample[:3], "last3": sample[-3:]},
        "statistic": "per-task macro total = h/n over (info_recall, analysis, "
                     "presentation), via arm_verdicts.macro_for",
        "decision_rule": {
            "judge_noise_sd": "stdev(delta_i, ddof=1) over the paired sample, "
                              "delta_i = macro(run2) - macro(run1)",
            "protocol_sd_reference": PROTOCOL_SD,
            "floor": FLOOR,
            "ge_protocol_sd": "indistinguishable_from_judge_noise (downgrade the "
                              "-0.0123 SIGNED protocol-effect claim)",
            "le_floor": "judge_quiet (measurement defensible as-is)",
            "between": "disclose_widen (requote MDD80 with noise in quadrature)",
        },
    }
    path = os.path.join(RES, "r13_design.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(design, fh, ensure_ascii=False, indent=2)
    return path


def decide(sd: float) -> Tuple[str, str]:
    if sd >= PROTOCOL_SD:
        return ("indistinguishable_from_judge_noise",
                f"judge_noise_sd={sd:.4f} >= protocol_sd={PROTOCOL_SD}: the §77 "
                f"protocol effect -0.0123 is not separable from judge run-to-run noise.")
    if sd <= FLOOR:
        return ("judge_quiet",
                f"judge_noise_sd={sd:.4f} <= floor={FLOOR}: the judge is quieter than "
                f"the pre-registered floor; measurement is defensible as-is.")
    return ("disclose_widen",
            f"judge_noise_sd={sd:.4f} in ({FLOOR}, {PROTOCOL_SD}): requote every arm "
            f"delta's MDD80 with noise added in quadrature and widen the protocol CI.")


def main() -> int:
    os.makedirs(RES, exist_ok=True)
    sample = _sample_idx()
    design_path = write_design(sample)

    files = av.result_files()
    run1 = load_ok(files[RUN1_LABEL])
    run2 = load_ok(files.get(RUN2_LABEL, ""))

    out: dict = {
        "experiment": "P3.1 judge self-agreement",
        "design": design_path,
        "run1_n": len(run1),
        "run2_n": len(run2),
        "sample_n": N_SAMPLE,
        "sample_idx": sample,
        "paired_n": 0,
    }

    if not run2:
        out["run2_pending"] = True
        out["note"] = ("run-2 file not present yet; launch the re-judgement then "
                       "re-run this script to compute the stability statistics.")
        verdict = "pending"
    else:
        deltas: List[float] = []
        exact = 0
        per_dim_agree = {d: 0 for d in DIMS}
        for i in sample:
            if i not in run1 or i not in run2:
                continue
            m1 = av.macro_for(run1[i], DIMS)
            m2 = av.macro_for(run2[i], DIMS)
            deltas.append(m2 - m1)
            if m1 == m2:
                exact += 1
        n = len(deltas)
        out["paired_n"] = n
        out["mean_delta"] = sum(deltas) / n if n else None
        out["judge_noise_sd"] = stdev(deltas) if n >= 2 else None
        out["exact_agreement_n"] = exact
        out["exact_agreement"] = exact / n if n else None
        out["max_abs_delta"] = max((abs(d) for d in deltas), default=None)
        verdict, text = decide(out["judge_noise_sd"]) if n >= 2 else ("pending", "")
        out["verdict"] = verdict
        out["verdict_text"] = text

    out_path = os.path.join(RES, "r13_judge_stability.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print(f"wrote {design_path}")
    print(f"wrote {out_path}")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
