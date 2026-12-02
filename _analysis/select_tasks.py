#!/usr/bin/env python3
"""Pick the tasks that carry the most mass for ONE mechanism, and write a query file.

    select_tasks.py --mech compliance|retrieval|analysis --n 6 --out /path/query.jsonl

Mass definitions (all measured on the baseline arm, all zero judge cost):
  compliance : prose-carried, score-0 criteria whose quote span is in the writer's OWN
               notes  (container_support_baseline.json -> per_task[idx]['prose']['notes'])
               => "the writer had it and did not assert it" (playbook 7m)
  retrieval  : criteria whose span was never retrieved at all
               (criterion_layer_baseline.json -> layer == 'absent')
  analysis   : criteria in the `analysis` dimension (the dimension the refusal tax hits)

Rationale: credits are the binding constraint and judge noise is large, so spend them
where the mechanism's own mass is, not on a uniform prefix of the task list. The runner
takes the first --limit rows, so a mechanism-selected query file IS the arm's design;
convert_dr_output.py maps rows back to canonical idx by task id, so judged output and
every instrument stay comparable with the baseline.
"""
import argparse, json, os
from collections import Counter

B = "<HOST_WORKSPACE>"
Q = os.path.join(B, "_pilot", "drb2_query.jsonl")


def load_query():
    ids = []
    with open(Q, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                ids.append(json.loads(line))
    return ids


def mass_compliance():
    p = os.path.join(B, "_analysis", "results", "container_support_baseline.json")
    # per_task is keyed by score first: only score-0 (the gap) counts here
    d = json.load(open(p, encoding="utf-8"))["per_task"]["0"]
    return {int(k): v.get("prose", {}).get("notes", 0) for k, v in d.items()}


def mass_retrieval():
    p = os.path.join(B, "_analysis", "results", "criterion_layer_baseline.json")
    rows = json.load(open(p, encoding="utf-8"))["rows"]
    return dict(Counter(r["idx"] for r in rows if r.get("layer") == "absent"))


def mass_analysis():
    p = os.path.join(B, "_analysis", "results", "criterion_layer_baseline.json")
    rows = json.load(open(p, encoding="utf-8"))["rows"]
    return dict(Counter(r["idx"] for r in rows if r.get("dim") == "analysis"))


MECHS = {"compliance": mass_compliance, "retrieval": mass_retrieval, "analysis": mass_analysis}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mech", required=True, choices=sorted(MECHS))
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    mass = MECHS[args.mech]()
    total = sum(mass.values())
    ranked = sorted(mass.items(), key=lambda kv: (-kv[1], kv[0]))
    picked = ranked[: args.n]
    # canonical task order (order does not matter: the converter joins by id)
    by_idx = {}
    for pos, row in enumerate(load_query(), start=1):
        by_idx[pos] = row
    sel = [by_idx[i] for i, _ in picked if i in by_idx]
    with open(args.out, "w", encoding="utf-8") as fh:
        for row in sel:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"mechanism={args.mech}  total mass={total}  picked n={len(sel)}")
    run = 0
    for idx, m in picked:
        run += m
        print(f"    idx {idx:>4}  mass={m:<5}  cumulative={run} ({run/total:.1%})")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
