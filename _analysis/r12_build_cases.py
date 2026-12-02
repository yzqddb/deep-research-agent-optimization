#!/usr/bin/env python3
"""r12 step 1: emit a reading sheet of zero-scored cells with the closest report sentences.

The regex classifier in r12_proposition_gap.py is triage only - it cannot certify a
label. This script builds a compact, human-readable sheet so the labels can be read
off the evidence: for each drawn zero cell, the criterion, the judge's reason, and the
two report sentences that get closest to the criterion's payload.

Output:
  _analysis/results/r12_cases.jsonl   machine-readable
  _analysis/results/r12_cases.md      the sheet to read (one block per case)

Usage: r12_build_cases.py [--n=40] [--seed=20261201]
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from r12_proposition_gap import (SEED, carriers, criterion_parts, feats,  # noqa: E402
                                 load_populations, load_report, norm_text,
                                 numeric_values, present, quoted_spans)

RES = os.path.join(HERE, "results")
N = 40


def score_carriers(crit_feats, vals, report_text):
    """Rank prose sentences / table rows by (values present, subject overlap)."""
    out = []
    for i, c in enumerate(carriers(report_text)):
        nv = sum(1 for v in vals if present(c["norm"], v["span"], v["numeric"]))
        ov = len(crit_feats & feats(c["text"]))
        out.append((nv, ov, i, c["text"].strip()))
    out.sort(key=lambda t: (-t[0], -t[1]))
    keep = []
    for nv, ov, i, txt in out:
        if nv == 0 and ov == 0:
            break
        if txt in [k[3] for k in keep]:
            continue
        keep.append((nv, ov, i, txt))
        if len(keep) == 2:
            break
    return keep


def main() -> int:
    n, seed = N, SEED
    for a in sys.argv[1:]:
        if a.startswith("--n="):
            n = int(a.split("=", 1)[1])
        elif a.startswith("--seed="):
            seed = int(a.split("=", 1)[1])

    pops = load_populations()
    cases, md = [], []
    for name, arm, rows, desc in pops:
        ordered = sorted(rows, key=lambda r: (str(r["idx"]), r["dim"], r["criterion"]))
        rng = random.Random(seed)
        drawn = ordered if n >= len(ordered) else rng.sample(ordered, n)
        for k, r in enumerate(drawn, 1):
            text = load_report(arm, r["idx"])
            subj, kind, vals, subj_feats = criterion_parts(r["criterion"])
            best = score_carriers(subj_feats, vals, text)
            case = {
                "case_id": "%s#%02d" % (name, k),
                "pop": name, "arm": arm, "idx": r["idx"], "dim": r["dim"],
                "criterion": r["criterion"], "reason": (r.get("reason") or "").strip(),
                "quotes": quoted_spans(r["criterion"])[:6],
                "numbers": numeric_values(r["criterion"])[:6],
                "subject": subj, "subject_kind": kind,
                "candidates": [{"values_present": nv, "overlap": ov, "text": txt[:400]}
                               for nv, ov, _i, txt in best],
            }
            cases.append(case)
            md.append("### %s | idx %s | %s | %s" % (case["case_id"], case["idx"],
                                                     r["dim"], name))
            md.append("CRIT: " + r["criterion"].replace("\n", " ")[:700])
            if case["reason"]:
                md.append("JUDGE: " + case["reason"].replace("\n", " ")[:500])
            md.append("PAYLOAD: quotes=%s nums=%s subj=%r" %
                      (case["quotes"], case["numbers"], subj))
            for c in case["candidates"]:
                md.append("  CLOSE(n=%d,ov=%d): %s" % (c["values_present"], c["overlap"],
                                                       c["text"].replace("\n", " ")))
            md.append("")

    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "r12_cases.jsonl"), "w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    with open(os.path.join(RES, "r12_cases.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("wrote %d cases (%s)" % (len(cases), os.path.join(RES, "r12_cases.md")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
