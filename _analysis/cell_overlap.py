"""Do the two biggest "fixable" cells overlap, or are they disjoint?

The synthesis document lists several upper bounds, each computed on its own
population:

* compliance cell (prose x notes): 346 criteria = +0.0892  (`container_support.py`)
* notes-handoff cell: lower 236 / upper 598 = +0.0608 .. +0.1541 (`notes_variant_probe.py`)
* layout/container rule family: n=53 = +0.0137 (`assertion_headroom.py`)

Adding those numbers is only legitimate if the populations are disjoint.  This
script answers that question instead of assuming it: it re-derives the handoff
candidates from the variant probe, joins them to the per-criterion rows of
`criterion_layer_<arm>.json` (which carry `score` and the best `layer` a span was
found in), and reports the intersection.

Join key: (task_id, dim, criterion).  The probe rows do not store the criterion
text, so the criterion is recovered from the census row with the same
(task_id, dim, claim) and then matched against the layer rows.

Do NOT key the join on `idx`: the two artifacts number tasks differently
(measured: 130 distinct idx in the layer rows vs 111 in the census, with idx 1
pointing at `task7` in one file and at the migrant-housing task in the other),
which silently leaves ~72% of the probe rows unresolved.  Task ids (`task2+`,
`task7`, ...) are the stable identifier.

Usage:
  python _analysis/cell_overlap.py \
      --probe _analysis/results/notes_variant_probe_baseline_grouped.json \
      --census _analysis/results/doi_abstention_census_baseline_grouped.json \
      --layers _analysis/results/criterion_layer_baseline.json \
      [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import os
import re
from typing import Dict, List, Set, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

Key = Tuple[str, str, str]          # (task_id, dim, criterion)


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def layer_rows(path: str) -> Tuple[List[dict], Dict[Key, dict]]:
    rows = load_json(path)["rows"]
    return rows, {(r["task_id"], r["dim"], r["criterion"]): r for r in rows}


def census_index(path: str) -> Dict[Tuple[str, str, str], str]:
    """(task_id, dim, claim) -> criterion text."""
    out: Dict[Tuple[str, str, str], str] = {}
    for task in load_json(path)["per_task"]:
        tid = str(task.get("id") or "")
        for r in task.get("rows", []):
            out[(tid, r["dim"], r["claim"])] = r["criterion"]
    return out


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s or "")


def probe_keys(probe: dict, cidx: Dict[Tuple[str, str, str], str],
               lmap: Dict[Key, dict]) -> Tuple[Dict[str, Set[Key]], int]:
    """stage -> set of criterion keys.  `absent` is the defensible lower bound.

    The census criterion text and the layer-row criterion text do not always
    compare equal (invisible whitespace/annotation differences), so the join
    falls back to a whitespace-normalised index and finally to "same
    (task_id, dim) and the criterion contains the claim token".  Unresolvable
    rows are counted and reported instead of silently dropped.
    """
    by_norm = {norm(r["criterion"]): k for k, r in lmap.items()}
    by_taskdim: Dict[Tuple[str, str], List[Key]] = {}
    for k in lmap:
        by_taskdim.setdefault((k[0], k[1]), []).append(k)

    buckets: Dict[str, Set[Key]] = {"absent": set(), "all": set()}
    unresolved = 0
    for r in probe["rows"]:
        tid = str(r.get("id") or "")
        crit = cidx.get((tid, r["dim"], r["claim"]))
        if not crit:
            unresolved += 1
            continue
        k = (tid, r["dim"], crit)
        if k not in lmap:
            k2 = by_norm.get(norm(crit))
            if k2 is None:
                cands = [c for c in by_taskdim.get((tid, r["dim"]), [])
                         if norm(r["claim"]) in norm(c[2])]
                k2 = cands[0] if len(cands) == 1 else None
            if k2 is None:
                unresolved += 1
                continue
            k = k2
        buckets["all"].add(k)
        if r["stage"] == "absent":
            buckets["absent"].add(k)
    return buckets, unresolved


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", default=os.path.join(
        HERE, "results", "notes_variant_probe_baseline_grouped.json"))
    ap.add_argument("--census", default=os.path.join(
        HERE, "results", "doi_abstention_census_baseline_grouped.json"))
    ap.add_argument("--layers", default=os.path.join(
        HERE, "results", "criterion_layer_baseline.json"))
    ap.add_argument("--json", dest="json_out", default="")
    args = ap.parse_args()

    rows, lmap = layer_rows(args.layers)
    cidx = census_index(args.census)
    buckets, unresolved = probe_keys(load_json(args.probe), cidx, lmap)
    total = 3880
    per = 1.0 / total

    # the "container / compliance" family: the criterion IS talked about in the
    # report (a span is present) yet scores zero.  The published compliance cell
    # narrows this further to carriers whose first span lives in the notes.
    in_report_zero: Set[Key] = {k for k, r in lmap.items()
                                if r["score"] == 0 and r["layer"] == "report"}
    earned: Set[Key] = {k for k, r in lmap.items() if r["score"] == 1}
    absent: Set[Key] = {k for k, r in lmap.items() if r["layer"] == "absent"}
    scores = {k: r["score"] for k, r in lmap.items()}

    def block(name: str, keys: Set[Key]) -> dict:
        return {
            "name": name,
            "n": len(keys),
            "pts": round(len(keys) * per, 5),
            "overlap_with_in_report_zero": len(keys & in_report_zero),
            "overlap_pct": round(100.0 * len(keys & in_report_zero) / len(keys), 2) if keys else 0.0,
            "score1": sum(1 for k in keys if scores.get(k) == 1),
            "score0": sum(1 for k in keys if scores.get(k) == 0),
            "layer_report": sum(1 for k in keys if lmap[k]["layer"] == "report"),
            "layer_absent": sum(1 for k in keys if k in absent),
        }

    out = {
        "probe": args.probe,
        "census": args.census,
        "layers": args.layers,
        "total_criteria": total,
        "per_criterion": round(per, 8),
        "unresolved_probe_rows": unresolved,
        "families": {
            "in_report_zero": {"n": len(in_report_zero), "pts": round(len(in_report_zero) * per, 5)},
            "handoff_absent": block("handoff_absent", buckets["absent"]),
            "handoff_all": block("handoff_all", buckets["all"]),
        },
        "union": {},
    }

    for label, keys in (("handoff_absent", buckets["absent"]), ("handoff_all", buckets["all"])):
        u = keys | in_report_zero
        out["union"][label] = {
            "union_n": len(u),
            "union_pts": round(len(u) * per, 5),
            "sum_of_parts_pts": round((len(keys) + len(in_report_zero)) * per, 5),
            "double_counted_n": len(keys & in_report_zero),
        }

    print(f"layers: {len(rows)} rows   in-report-but-zero: {len(in_report_zero)} ({len(in_report_zero)*per:+.4f})")
    print(f"probe rows that could not be joined to a layer row: {unresolved}")
    for label in ("handoff_absent", "handoff_all"):
        f = out["families"][label]
        print(f"\n{label}: n={f['n']} ({f['pts']:+.4f})")
        print(f"   score==1 (already earned): {f['score1']}   score==0: {f['score0']}")
        print(f"   layer==report: {f['layer_report']}   layer==absent: {f['layer_absent']}")
        print(f"   overlap with in-report-but-zero: {f['overlap_with_in_report_zero']} "
              f"({f['overlap_pct']}% of the handoff cell)")
        u = out["union"][label]
        print(f"   union: {u['union_n']} = {u['union_pts']:+.4f} pts "
              f"(sum of the two parts would say {u['sum_of_parts_pts']:+.4f} => "
              f"{u['double_counted_n']} double-counted)")
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
        print(f"\nwrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
