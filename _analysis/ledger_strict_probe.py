"""Ledger strict-presence probe (candidate 4a of the S3 follow-up).

WHY THIS EXISTS
---------------
`rubric_loss_ledger.py` decides presence with an ANY-token test
(`present(tokens, text)`): one distinctive number or term appearing anywhere in
the text counts as "the agent held this value".  That makes every loss share it
reports a LOWER bound - and it is the test the S3 pre-flight used to claim a
reach ceiling of 0.0198, i.e. an upper bound on the TREATMENT measured with a
test that is generous to the BASELINE.  The two errors push in opposite
directions and the honest statement is a bracket, not a point.

This probe recomputes the SAME layer attribution with a strict, paired-context
test (see `reach_common.strict_present`) in a single pass, so for every arm we
get:

    loss_lenient <= loss_true <= loss_strict

It also reproduces the lenient column bit-for-bit against the frozen artifact
and FAILS LOUDLY if it does not - that is the correctness check on the probe
itself.  Nothing in `rubric_loss_ledger.py` is modified: its bytes are pinned by
`results/s3_design_v2.json` and audit §24.

OUTPUT
------
`_analysis/results/ledger_strict_probe.json` (+ optional TSV row dump):

  * tally_lenient / tally_strict and the migration matrix between them;
  * the held-but-undelivered share (D1's headline) under both tests, and the
    per-task delivery statistic `deliv_i = (notes_only_i + bodies_only_i)/scored_i`
    for both, with paired delta mean/sd and MDD80 - because the strictly
    measured share is the sizing number a future arm must be pre-registered
    against, not the generous one;
  * `single_token_zero_cells`, so the reader can see how much of the strict
    signal could be vacuous (it is not: vacuous cells cannot migrate).

Usage:
  python ledger_strict_probe.py                          # both arms, full run
  python ledger_strict_probe.py --arms p0v2_20 --limit 3 # smoke test
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import statistics
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import rubric_loss_ledger as R          # noqa: E402
import reach_common as RC               # noqa: E402

DEFAULT_ARMS = ("baseline", "p0v2_20")
FIELDS = ("earned", "zero", "report", "notes_only", "bodies_only", "nowhere",
          "no_token", "no_token_earned")


def probe_arm(label: str, max_df: int = 5, limit: int = 0,
              dump_rows: List[tuple] | None = None) -> dict:
    """One arm, one pass: lenient (reproducing the ledger) + strict."""
    art = RC.load_ledger_arm(label)
    runs, result = RC.resolve(art["runs"]), RC.resolve(art["result"])
    tasks_path = RC.resolve(art["tasks_path"])
    tasks = R.load_tasks(tasks_path)
    if limit:
        tasks = tasks[:limit]
    scores = R.load_scores(result)

    tally_l: collections.Counter = collections.Counter()
    tally_s: collections.Counter = collections.Counter()
    mig: collections.Counter = collections.Counter()
    per_task: List[dict] = []
    missing: List[int] = []
    single_token_zeros = 0
    total_scored = 0

    for idx, task in enumerate(tasks, start=1):
        cells = scores.get(idx)
        if not cells:
            continue
        tid = str(task.get("id") or "")
        work = os.path.join(runs, tid)
        if not tid or not os.path.isdir(work):
            missing.append(idx)
            continue
        rep, not_, bod = R.report_of(work), R.notes_of(work), R.bodies_of(work)
        rub = R.rubric_of(task)
        crits = [c for dim in rub for c in rub[dim]]
        kept = R.distinctive(crits, max_df)
        scored = 0
        lost_l = lost_s = 0
        for dim, dim_crits in rub.items():
            dim_cells = cells.get(dim) or {}
            for crit in dim_crits:
                cell = dim_cells.get(crit)
                if not cell:
                    continue
                sc = cell.get("score")
                if sc is None:
                    continue
                try:
                    sc = int(sc)
                except (TypeError, ValueError):
                    continue
                scored += 1
                toks = kept.get(crit) or set()
                if not toks:
                    tally_l["no_token"] += 1
                    tally_s["no_token"] += 1
                    if sc == 1:
                        tally_l["no_token_earned"] += 1
                        tally_s["no_token_earned"] += 1
                if sc == 1:
                    tally_l["earned"] += 1
                    tally_s["earned"] += 1
                    continue
                tally_l["zero"] += 1
                tally_s["zero"] += 1
                if len(toks) < 2:
                    single_token_zeros += 1
                # lenient (identical code path to build_ledger)
                lvl_l = ("report" if R.present(toks, rep) else
                         "notes_only" if R.present(toks, not_) else
                         "bodies_only" if R.present(toks, bod) else "nowhere")
                # strict
                lvl_s = RC.layer_of(toks, rep, not_, bod, strict=True)
                tally_l[lvl_l] += 1
                tally_s[lvl_s] += 1
                mig[f"{lvl_l}->{lvl_s}"] += 1
                if lvl_l in ("notes_only", "bodies_only"):
                    lost_l += 1
                if lvl_s in ("notes_only", "bodies_only"):
                    lost_s += 1
                if dump_rows is not None:
                    dump_rows.append((label, idx, tid, dim, sc, lvl_l, lvl_s, crit))
        total_scored += scored
        per_task.append({
            "idx": idx, "id": tid, "scored": scored,
            "lost_lenient": lost_l, "lost_strict": lost_s,
            "deliv_lenient": (lost_l / scored) if scored else 0.0,
            "deliv_strict": (lost_s / scored) if scored else 0.0,
        })

    # -- self-check: the lenient column must reproduce the frozen artifact ----
    art_tally = {k: int(art["tally"].get(k, 0)) for k in FIELDS}
    my_tally = {k: int(tally_l.get(k, 0)) for k in FIELDS}
    scored_ok = (total_scored == int(art.get("total_scored", -1)))
    if not limit:
        assert my_tally == art_tally, (
            "lenient column does not reproduce %s:\n  probe   %s\n  artifact %s"
            % (label, my_tally, art_tally))
        assert scored_ok, (f"scored count {total_scored} != artifact "
                           f"{art.get('total_scored')}")

    def shares(t: collections.Counter) -> Dict[str, float]:
        tot = total_scored or 1
        return {
            "report": t["report"] / tot,
            "notes_only": t["notes_only"] / tot,
            "bodies_only": t["bodies_only"] / tot,
            "nowhere": t["nowhere"] / tot,
            "held_but_undelivered": (t["notes_only"] + t["bodies_only"]) / tot,
        }

    return {
        "runs": art["runs"], "result": art["result"],
        "tasks_path": art["tasks_path"],
        "tasks": len(per_task), "total_scored": total_scored,
        "tally_lenient": my_tally,
        "tally_strict": {k: int(tally_s.get(k, 0)) for k in FIELDS},
        "self_check": {
            "artifact": f"rubric_loss_ledger_{label}.json",
            "artifact_total_scored": int(art.get("total_scored", -1)),
            "lenient_tally_matches": my_tally == art_tally,
            "scored_matches": scored_ok,
        },
        "migrations": dict(sorted(mig.items())),
        "single_token_zero_cells": single_token_zeros,
        "shares_lenient": shares(tally_l),
        "shares_strict": shares(tally_s),
        "per_task": per_task,
        "tasks_missing_corpus": missing,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--arms", default=",".join(DEFAULT_ARMS))
    ap.add_argument("--max-df", type=int, default=5)
    ap.add_argument("--limit", type=int, default=0,
                    help="probe only the first N tasks (smoke test)")
    ap.add_argument("--json", default=os.path.join(
        HERE, "results", "ledger_strict_probe.json"))
    ap.add_argument("--dump-rows", default="")
    args = ap.parse_args()

    arms = [a.strip() for a in args.arms.split(",") if a.strip()]
    rows: List[tuple] = [] if args.dump_rows else None
    out = {
        "probe": "ledger strict-presence probe (candidate 4a)",
        "method": ("one pass per arm computing the ledger's lenient any-token "
                   "layer and a strict paired-context layer "
                   f"(window {RC.PAIR_WINDOW} chars, all numeric tokens "
                   "required); lenient must reproduce the frozen artifact"),
        "max_df": args.max_df,
        "pair_window": RC.PAIR_WINDOW,
        "arms": {},
    }
    for label in arms:
        print(f"== {label} ==", flush=True)
        d = probe_arm(label, max_df=args.max_df, limit=args.limit,
                      dump_rows=rows)
        out["arms"][label] = d
        print("  scored %d (artifact %d) lenient reproduced: %s"
              % (d["total_scored"], d["self_check"]["artifact_total_scored"],
                 d["self_check"]["lenient_tally_matches"]), flush=True)
        sl, ss = d["shares_lenient"], d["shares_strict"]
        print("  held-but-undelivered: lenient %.4f  strict %.4f"
              % (sl["held_but_undelivered"], ss["held_but_undelivered"]))
        print("  report share: lenient %.4f  strict %.4f"
              % (sl["report"], ss["report"]), flush=True)

    if len(arms) == 2 and not args.limit:
        a, b = out["arms"][arms[0]], out["arms"][arms[1]]
        pal = {r["idx"]: r for r in a["per_task"]}
        pbl = {r["idx"]: r for r in b["per_task"]}
        stats = {}
        for key in ("deliv_lenient", "deliv_strict"):
            st = RC.paired_stats(pal, pbl, key)
            if st:
                st["mdd80_paired"] = RC.mdd80(st["delta_sd"], st["n"])
                stats[key] = st
        out["paired"] = stats
        d_s = stats["deliv_strict"]
        print("\npaired deliv_strict: delta %+.4f (sd %.4f, n %d)  MDD80 %.4f"
              % (d_s["delta_mean"], d_s["delta_sd"], d_s["n"],
                 d_s["mdd80_paired"]))
        print("  D1 bracket: lenient %.4f .. strict %.4f  (floor %.3f)"
              % (a["shares_lenient"]["held_but_undelivered"],
                 a["shares_strict"]["held_but_undelivered"], RC.FLOOR))

    os.makedirs(os.path.dirname(args.json), exist_ok=True)
    with open(args.json, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f"\nwrote {args.json}")
    if args.dump_rows and rows:
        with open(args.dump_rows, "w", encoding="utf-8") as fh:
            fh.write("arm\tidx\ttask_id\tdim\tscore\tlayer_lenient\t"
                     "layer_strict\tcriterion\n")
            for r in rows:
                fh.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")
        print(f"wrote {args.dump_rows} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
