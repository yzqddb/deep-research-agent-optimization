#!/usr/bin/env python
"""Re-derive the assertion-rate headline without the note-name contamination.

The r8 instrument takes the numeric tokens of the WHOLE worklist line, and every
line is ``'<n>. [note_xxxxxx.md] <claim>'``.  The note-file id's digits therefore
enter the requirement (a claim from ``note_0aa265.md`` demands the report contain
``0`` and ``265``), which both inflates the denominator (claims that carry no real
number still count as numeric) and depresses the rate (nearly every claim demands
two extra accidental digits).

This script recomputes, over the same 132 r7 reports:
  * ``raw``      - exactly the r8 rule (reproduces the published 27.1%);
  * ``stripped`` - the rule with the ``[note_...]`` prefix removed first;
  * the quintile table and Pearson correlation for each, so the published claim
    "the rate is flat in list length" can be re-tested on the corrected metric.

Usage: "$B/ms-agent/venv/bin/python" _analysis/assertion_rate_stripped.py
Writes: _analysis/results/assertion_rate_stripped.json
"""

import importlib.util
import json
import os
import re
import statistics
import sys
import types

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BT = os.path.join(B, "DeepResearch Bench II", "DeepResearch-Bench-II")
RES = os.path.join(B, "ms-agent/ms-agent/eval/dr_bench/results/runs_r7",
                   "ms_deepresearch_v2_r7")
REPORTS = os.path.join(BT, "report_r7", "ms_deepresearch_v2_r7")
QUERY = os.path.join(B, "_pilot", "drb2_query.jsonl")
OUT = os.path.join(B, "_analysis", "results", "assertion_rate_stripped.json")

NUM = re.compile(r"\d+(?:[.,]\d+)?")
NAME = re.compile(r"^\[note_[^\]]+\]\s*")


def load_report_tool(tree="ms-agent-r10"):
    path = os.path.join(B, tree, "projects", "deep_research", "v2", "tools", "report_tool.py")
    name = "as_" + tree.replace("-", "_")
    pkg = types.ModuleType(name)
    pkg.__path__ = [os.path.dirname(path)]
    sys.modules[name] = pkg
    spec = importlib.util.spec_from_file_location(name + ".report_tool", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def claim_lines(worklist):
    return [re.sub(r"^\d+\.\s*", "", ln).strip()
            for ln in worklist.split("\n") if re.match(r"^\d+\.\s", ln)]


def num_tokens(text):
    return set(NUM.findall(text))


def pearson(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return cov / den if den else 0.0


def main() -> int:
    rt = load_report_tool()
    query = [json.loads(ln) for ln in open(QUERY, encoding="utf-8") if ln.strip()]
    dir_by_idx = {i + 1: row["id"] for i, row in enumerate(query)}

    rows = []
    for idx in range(1, 133):
        notes = os.path.join(RES, dir_by_idx[idx], "evidence", "notes")
        report_path = os.path.join(REPORTS, "idx-%d.md" % idx)
        if not (os.path.isdir(notes) and os.path.exists(report_path)):
            continue
        worklist = rt.build_assertion_worklist(notes)
        report = " ".join(open(report_path, encoding="utf-8", errors="ignore").read().split())
        reported = num_tokens(report)
        claims = claim_lines(worklist)
        raw_n = raw_a = st_n = st_a = 0
        for claim in claims:
            need = num_tokens(claim)
            if need:
                raw_n += 1
                if need <= reported:
                    raw_a += 1
            body = NAME.sub("", claim)
            need_b = num_tokens(body)
            if need_b:
                st_n += 1
                if need_b <= reported:
                    st_a += 1
        rows.append({"idx": idx, "task": dir_by_idx[idx], "claims": len(claims),
                     "raw_numeric": raw_n, "raw_asserted": raw_a,
                     "stripped_numeric": st_n, "stripped_asserted": st_a,
                     "raw_rate": raw_a / raw_n if raw_n else 0.0,
                     "stripped_rate": st_a / st_n if st_n else 0.0})

    def pool(key_n, key_a):
        n = sum(r[key_n] for r in rows)
        a = sum(r[key_a] for r in rows)
        return n, a, round(100.0 * a / n, 1)

    def quintiles(rate_key):
        ordered = sorted(rows, key=lambda r: r["claims"])
        q = len(ordered) // 5
        out = []
        for k in range(5):
            part = ordered[k * q:(k + 1) * q] if k < 4 else ordered[4 * q:]
            n = sum(r["stripped_numeric"] if rate_key == "stripped_rate" else r["raw_numeric"]
                    for r in part)
            a = sum(r["stripped_asserted"] if rate_key == "stripped_rate" else r["raw_asserted"]
                    for r in part)
            out.append({"quintile": k + 1, "tasks": len(part),
                        "mean_claims": round(statistics.mean(r["claims"] for r in part), 1),
                        "rate": round(100.0 * a / n, 1) if n else None})
        return out

    raw_n, raw_a, raw_rate = pool("raw_numeric", "raw_asserted")
    st_n, st_a, st_rate = pool("stripped_numeric", "stripped_asserted")
    payload = {
        "experiment": "Assertion-rate headline re-derived without the note-name contamination",
        "defect": ("worklist lines are '<n>. [note_xxxxxx.md] <claim>'; the r8 test takes the "
                   "numeric tokens of the whole line, so the note-file id's digits are required "
                   "in the report"),
        "tasks": len(rows),
        "raw": {"numeric_claims": raw_n, "asserted": raw_a, "rate": raw_rate,
                "mean_claims_per_task": round(statistics.mean(r["claims"] for r in rows), 1),
                "pearson_claims_vs_rate": round(pearson([r["claims"] for r in rows],
                                                        [r["raw_rate"] for r in rows]), 3),
                "by_quintile": quintiles("raw_rate")},
        "stripped": {"numeric_claims": st_n, "asserted": st_a, "rate": st_rate,
                     "pearson_claims_vs_rate": round(pearson([r["claims"] for r in rows],
                                                             [r["stripped_rate"] for r in rows]), 3),
                     "by_quintile": quintiles("stripped_rate")},
        "claims_total": sum(r["claims"] for r in rows),
        "claims_dropped_by_stripping":
            sum(r["raw_numeric"] - r["stripped_numeric"] for r in rows),
        "rows": rows,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in payload.items() if k != "rows"},
                     ensure_ascii=False, indent=2))
    print("\nper-task raw -> stripped:")
    for r in rows:
        print("  %-3d %-8s claims=%-4d raw %5.1f (%d/%d)  stripped %5.1f (%d/%d)" % (
            r["idx"], r["task"], r["claims"], 100.0 * r["raw_rate"],
            r["raw_asserted"], r["raw_numeric"], 100.0 * r["stripped_rate"],
            r["stripped_asserted"], r["stripped_numeric"]))
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
