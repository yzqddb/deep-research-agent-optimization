# Interim name-level indicator: R1 vs baseline on the same 15 finished tasks
(judge-free; generated 2026-11-19 16:26, before any R1 scoring)

Method: symlink the 15 tasks that R1 has finished into a filtered runs root, run
the same for baseline, then `name_loss_trace.py --runs <dir>`. Quoted spans come
from the rubric, so the two arms are measured on identical units.

| layer | baseline | R1 | delta |
|---|---|---|---|
| report | 35.27% (146/414) | **39.86% (165/414)** | **+4.59 pp** |
| notes_only | 3.38% (14) | 1.45% (6) | -1.93 pp |
| bodies_only | 12.56% (52) | 13.53% (56) | +0.97 pp |
| absent | 48.79% (202) | 45.17% (187) | -3.62 pp |

Paired per task: mean delta report **+5.84 pp**, absent -7.57 pp,
notes_only -1.19 pp; sign test on report rate 10 W / 2 L / 3 T, p = 0.019
(one-sided). absent sign test 7/4/4, p = 0.274 (not significant).

Reading, with the caveats that matter:
* Direction is right on the bucket R1 targets (report up, notes only down) and it
  survives pairing, but `r(leading indicator, judge total) = +0.176` (n=130), so a
  +4.6 pp move here does NOT imply a +4.6 pp judge move.
* The 15 first tasks are easier than the 132-task average: baseline scores 48.79%
  absent here vs 52.99% over all 132. Compare only like-for-like.
* Biggest single win (task52, n=7) carries little weight; the pooled number and
  task1+/task51 (n=67/60) are the load-bearing ones.

Recipe (repeatable):
    TASKS="task1+ task2+ ..."; D=/tmp/nl_$RANDOM; mkdir -p $D/r1 $D/bl
    for t in $TASKS; do ln -s $RES/runs_r1/ms_deepresearch_v2_r1/$t $D/r1/$t
                       ln -s $RES/runs_baseline/ms_deepresearch_v2_baseline/$t $D/bl/$t; done
    $PY _analysis/name_loss_trace.py --runs $D/r1 --json $D/r1.json
    $PY _analysis/name_loss_trace.py --runs $D/bl --json $D/bl.json
