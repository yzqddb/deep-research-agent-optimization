"""reach.py - the general pre-flight that a proposed lever must pass before it is priced.

WHY (candidate 4b)
------------------
Every writer-side lever this project proposed was priced by its *intended* effect
("this should raise delivery") and only afterwards measured against the floor
0.023.  The S3 arm failed that way: its ceiling was 0.0017-0.0198 and nobody had
computed the crossing point before the design was frozen.  This CLI turns the
arithmetic that killed S3 into a reusable check over ANY arm that has a judged
result plus workdirs:

  1. build the delivery ledger for the arm (same instrument as
     `rubric_loss_ledger.py`, whose bytes are pinned by audit sections);
  2. state the REACH of each announced target bucket - a lever aimed at
     `bodies_only` can move at most that bucket's share of the scored criteria,
     and the bucket shares are what the pre-registration may promise;
  3. compare that reach with the pre-registered floor 0.023, and - when a control
     arm is supplied - report the paired per-task delivery delta, its sd, the
     MDD80 at the current n, and the n that WOULD be powered for a given effect;
  4. print the strict bracket from `results/ledger_strict_probe.json` when it
     exists, because the lenient any-token instrument is generous to the
     baseline and the two bracket the truth.

Usage (both arms of the p0v2_20 / baseline pair, as a check):
  "$B/ms-agent/venv/bin/python" _analysis/reach.py \
      --runs  "$B/ms-agent/ms-agent/eval/dr_bench/results/runs_p0_v2_20/ms_deepresearch_v2_p0_v2" \
      --result "$BT/result_ms_deepresearch_v2_p0_v2_20.jsonl" \
      --base-runs  "$B/ms-agent/ms-agent/eval/dr_bench/results/runs_baseline/ms_deepresearch_v2_baseline" \
      --base-result "$BT/result_ms_deepresearch_v2_baseline.jsonl" \
      --tasks "$BT/tasks_and_rubrics.jsonl" --label p0v2_20

Exit code is 0 always (this reports, it does not gate a pipeline); the verdict
line is the machine-readable statement.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import reach_common as RC          # noqa: E402
import rubric_loss_ledger as R     # noqa: E402

BUCKETS = ("report", "notes_only", "bodies_only", "nowhere")


def delivery(row: dict) -> Tuple[int, int]:
    """(delivered-but-lost, scored) for one per_task row."""
    led = row.get("ledger") or {}
    return int(led.get("notes_only", 0)) + int(led.get("bodies_only", 0)), int(row.get("scored", 0))


def per_task_delivery(led: dict) -> Dict[int, dict]:
    out = {}
    for row in led.get("per_task", []):
        lost, scored = delivery(row)
        out[int(row["idx"])] = {"scored": scored, "lost": lost,
                                "deliv": (lost / scored) if scored else 0.0}
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", required=True, help="arm workdir root (holds <task_id>/)")
    ap.add_argument("--result", required=True, help="arm judge result jsonl")
    ap.add_argument("--tasks", default=os.path.join(RC.BT, "tasks_and_rubrics.jsonl"))
    ap.add_argument("--label", default="arm")
    ap.add_argument("--max-df", type=int, default=5)
    ap.add_argument("--base-runs", default="", help="control arm workdir root")
    ap.add_argument("--base-result", default="", help="control arm judge result jsonl")
    ap.add_argument("--base-label", default="control")
    ap.add_argument("--ceiling", type=float, default=None,
                    help="override the reach with a measured carrier ceiling "
                         "(e.g. the appendix cap table's best cap)")
    ap.add_argument("--effect", type=float, default=RC.FLOOR,
                    help="effect size to power for (default: the 0.023 floor)")
    ap.add_argument("--json", dest="json_out", default="")
    args = ap.parse_args()

    led = R.build_ledger(args.runs, args.result, args.tasks, args.max_df)
    R.show(args.label, led)
    total = led["total_scored"] or 1
    t = led["tally"]
    shares = {b: t.get(b, 0) / total for b in BUCKETS}
    reach_deliv = shares["notes_only"] + shares["bodies_only"]
    reach = args.ceiling if args.ceiling is not None else reach_deliv

    print(f"\nREACH  held-but-undelivered = {t.get('notes_only', 0)}+{t.get('bodies_only', 0)}"
          f"/{total} = {reach_deliv:.4f}")
    for b in BUCKETS:
        print(f"       {b:<12} {t.get(b, 0):>5}  {shares[b]:.4f}"
              f"   (a lever aimed here can move at most this)")
    if args.ceiling is not None:
        print(f"       measured carrier ceiling overrides the reach: {reach:.4f}")
    print(f"       pre-registered floor {RC.FLOOR:.3f}  ->  "
          f"{'CLEARS' if reach > RC.FLOOR else 'CANNOT CLEAR'} the floor"
          f"   (crossing point: reach must exceed {RC.FLOOR:.4f})")

    out = {"label": args.label, "runs": args.runs, "result": args.result,
           "tasks_path": args.tasks, "max_df": args.max_df,
           "total_scored": total, "tally": dict(t),
           "shares": shares, "reach": reach, "floor": RC.FLOOR,
           "clears_floor": reach > RC.FLOOR, "effect_target": args.effect}

    # optional control: paired per-task delivery, sd, MDD80 and the powered n
    if args.base_runs and args.base_result:
        base = R.build_ledger(args.base_runs, args.base_result, args.tasks, args.max_df)
        R.show(args.base_label, base)
        a, b = per_task_delivery(base), per_task_delivery(led)
        st = RC.paired_stats(a, b, "deliv")
        if st:
            mdd = RC.mdd80(st["delta_sd"], st["n"])
            powered = (RC.Z80 * st["delta_sd"] / args.effect) ** 2 if args.effect else 0.0
            print(f"\nPAIRED  {args.label} - {args.base_label}: "
                  f"delta {st['delta_mean']:+.4f} (sd {st['delta_sd']:.4f}, n {st['n']})  "
                  f"MDD80 {mdd:.4f}")
            print(f"        powered n for an effect of {args.effect:.4f}: "
                  f"{int(powered) + 1}")
            out["paired"] = {"control": args.base_label, **st,
                             "mdd80": mdd, "powered_n_for_effect": int(powered) + 1}

    # strict bracket, if the probe has run for this arm
    probe = os.path.join(HERE, "results", "ledger_strict_probe.json")
    if os.path.exists(probe):
        try:
            with open(probe, encoding="utf-8") as fh:
                pr = json.load(fh)
        except (OSError, ValueError):
            pr = {}
        for key, d in (pr.get("arms") or {}).items():
            if d.get("runs") == args.runs or os.path.basename(d.get("runs", "")) == os.path.basename(args.runs):
                sl, ss = d["shares_lenient"], d["shares_strict"]
                print(f"\nBRACKET ({key}): held-but-undelivered "
                      f"{sl['held_but_undelivered']:.4f} (lenient) .. "
                      f"{ss['held_but_undelivered']:.4f} (strict)"
                      f"  report share {sl['report']:.4f} .. {ss['report']:.4f}")
                out["bracket"] = {"arm": key, "lenient": sl, "strict": ss}

    if args.effect > reach:
        print(f"\nVERDICT  a lever whose ceiling is {reach:.4f} is below the "
              f"{RC.FLOOR:.3f} floor at any sample size: do not price the arm.")
    else:
        need = (RC.Z80 * (out.get("paired", {}).get("delta_sd") or 0.0457)
                / args.effect) ** 2 + 1
        print(f"\nVERDICT  reach {reach:.4f} could clear the floor; the arm must "
              f"still be sized (>= {int(need)} tasks for an effect of "
              f"{args.effect:.4f} at the measured sd).")

    if args.json_out:
        os.makedirs(os.path.dirname(args.json_out), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        print("wrote", args.json_out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
