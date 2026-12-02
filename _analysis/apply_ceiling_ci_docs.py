#!/usr/bin/env python3
"""Patch the deliverable docs with the bootstrap intervals (§7n / RUNBOOK §42) and the
dimension-specific correction to the retrieval step."""
from __future__ import annotations

import os

B = "<HOST_WORKSPACE>/_analysis"
PB = os.path.join(B, "TRANSFERABLE_PLAYBOOK.md")
RB = os.path.join(B, "RUNBOOK_rounds.md")

POINTER = """Three arithmetic ceilings on that map (bounds, not forecasts): fixing **delivery only** takes
the criterion-level mean from +0.372 to **+0.426**; then making every delivered criterion
*asserted* takes it to **+0.642**; then perfecting retrieval to **+0.719**. So the ordering for
anyone improving a deep-research agent is **assertion (§1) > retrieval targeting (§2) >
delivery (§3)** — and note that the largest single block, +0.216, is the 824 delivered criteria
(21.2% of all) that the judge scored 0 *while the entity was already in the report*.
Intervals for all of these, resampled over tasks, are in §7n; the retrieval step is the one
step that does **not** survive at every dimension."""

NEW_POINTER = POINTER

SEC_7N = """### 7n. Intervals for the quality map — and the one step that is dimension-specific

`_analysis/ceiling_ci.py` re-derives the map from the persisted criterion-level rows, reconciles
it against `results/ceiling_baseline.json` (point estimates match exactly), and attaches 95%
intervals by resampling **tasks** — criteria inside one task share a report, a retrieval pass
and a judge, so criteria are not independent draws.

```
layer map  (n=3880 criteria, cluster bootstrap over tasks, B=2000, seed=20261119)
  mean criterion score       +0.3719   [ +0.3258, +0.4184 ]
  share report               43.48%    [  36.78%,   50.82% ]
  share absent               39.72%    [  32.87%,   46.75% ]
  own mean report            +0.5033   [ +0.4393, +0.5656 ]
  own mean absent            +0.3076   [ +0.2606, +0.3558 ]
  ceiling: fix delivery      +0.4255   [ +0.3789, +0.4710 ]
  ceiling: + assertion       +0.6415   [ +0.5899, +0.6951 ]
  ceiling: + retrieval       +0.7192   [ +0.6719, +0.7657 ]
  paired steps (same resamples):
    assertion step           +0.2160   [ +0.1709, +0.2641 ]
    retrieval step           +0.0777   [ +0.0434, +0.1161 ]
  compliance cell (§7m)        346 / 3880 = 8.92%   [ 6.05%, 12.06% ]
```

Two readings matter more than the intervals themselves.

1. **The ordering survives, but only as a *paired* comparison.** The layer shares are wide
   (report 36.8–50.8%, absent 32.9–46.8%) because task heterogeneity dominates; two overlapping
   marginal intervals say nothing about a *step*. The steps are computed inside each resample,
   which is why "assertion > retrieval > delivery" can be stated at all: +0.216 [0.171, 0.264]
   and +0.077 [0.043, 0.116] both exclude zero.
2. **The retrieval step is dimension-specific; the assertion step is universal.**

   | dimension | n | assertion step | retrieval step |
   |---|---|---|---|
   | `info_recall` | 2927 | +0.2166 [0.1601, 0.2789] | **+0.0884 [0.0455, 0.1368]** |
   | `analysis` | 627 | +0.2616 [0.1658, 0.3555] | +0.0093 [−0.0356, 0.0769] |
   | `presentation` | 326 | +0.1227 [0.0809, 0.1747] | +0.0217 [−0.0130, 0.0602] |

   In `analysis` and `presentation` the retrieval step's interval contains zero — the `absent`
   layer there already scores near the report layer (`analysis` absent own mean +0.4042), so
   "retrieve it" has almost nothing to add once criteria are asserted. **Rule: spend retrieval
   effort only where the absent layer is *worse* than the delivered layer — check `own_mean` per
   dimension before buying retrieval for that dimension.** It is a property of the benchmark's
   rubric, not of the agent, and it is free to check.

**Instrument rules added by this one.** Save the script that produced a headline number: the
quality map was originally computed by an unsaved heredoc, so the deliverable's central claim
could not be re-derived or interval'd until `ceiling_ci.py` re-created it. And when a claim is
about *steps* between nested quantities, compute the step inside each bootstrap resample — the
overlap of two marginal CIs is not a test.

"""

SEC_42 = """## 42. ceiling_ci.py: intervals for the quality map, and the dimension-specific retrieval step

`_analysis/ceiling_ci.py` — why: the deliverable's headline claim (the assertion block is worth
~+0.216 of criterion mean, delivery ~+0.054) came from a heredoc that was never saved, so it
could not be re-derived or given an interval.

Usage: `ceiling_ci.py [--rows results/criterion_layer_baseline.json] [--support
results/container_support_baseline.json] [--dim all|info_recall|analysis|presentation]
[--boot 2000] [--seed 20261119] [--json results/ceiling_ci_baseline.json]`

Reference values (baseline, 3880 criteria): mean +0.3719 [+0.3258, +0.4184]; ceilings
+0.4255 / +0.6415 / +0.7192; paired steps +0.2160 [+0.1709, +0.2641] and +0.0777
[+0.0434, +0.1161]; compliance cell 346/3880 = 8.92% [6.05%, 12.06%]. Per dimension the
retrieval step is +0.0884 (info_recall, excludes 0) but +0.0093 (analysis) and +0.0217
(presentation), both containing 0.

Rules:
1. **Cluster by task.** Criteria within a task share a report, a retrieval pass and a judge;
   resampling criteria produces intervals that are too narrow. Resample tasks, keep all their
   criteria.
2. **Steps are paired differences, not overlapping marginals.** Compute the nested ceilings in
   the same resample and difference them.
3. **Check the dimension before buying retrieval.** The retrieval step's value is a property of
   the rubric: it pays only where the `absent` own mean is well below the report own mean
   (`info_recall`), and is indistinguishable from zero where `absent` already scores near the
   top (`analysis`, `presentation`).
4. **A headline number needs a saved script.** If the number ends up in §-1 of the playbook, the
   code that produced it must exist in the repo and reproduce it.

"""


def main() -> int:
    pb = open(PB, encoding="utf-8").read()
    if "### 7n. Intervals for the quality map" in pb:
        print("[skip] playbook already patched")
    else:
        anchor = "## 8. The plan does not contain the names"
        assert pb.count(anchor) == 1, f"anchor count {pb.count(anchor)}"
        pb = pb.replace(anchor, SEC_7N + anchor)
        print("[ok] inserted §7n")
    old = """delivery (§3)** — and note that the largest single block, +0.216, is the 824 delivered criteria
(21.2% of all) that the judge scored 0 *while the entity was already in the report*."""
    new = old + """
Intervals for every number in this paragraph, resampled over tasks, are in §7n — where the
retrieval step is the one step that does **not** survive at every dimension."""
    if "are in §7n — where the" in pb:
        print("[skip] §-1 pointer already present")
    elif pb.count(old) == 1:
        pb = pb.replace(old, new)
        print("[ok] §-1 pointer added")
    else:
        print(f"[fail] §-1 pointer anchor count {pb.count(old)}")
    open(PB, "w", encoding="utf-8").write(pb)

    rb = open(RB, encoding="utf-8").read()
    if "## 42. ceiling_ci.py" in rb:
        print("[skip] runbook already patched")
    else:
        if not rb.endswith("\n"):
            rb += "\n"
        rb += "\n" + SEC_42
        open(RB, "w", encoding="utf-8").write(rb)
        print("[ok] inserted RUNBOOK §42")

    for p in (PB, RB):
        print(f"{os.path.basename(p)}: {sum(1 for _ in open(p, encoding='utf-8'))} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
