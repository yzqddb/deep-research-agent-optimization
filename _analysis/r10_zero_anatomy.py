#!/usr/bin/env python3
"""R10 / P0: anatomy of zero-scored rubric criteria whose value is ALREADY in the report.

The loss ledger says 80.0% of zero-scored criteria sit in the "report" cell - the graded value is
present somewhere in the report text - and that recovering them is worth roughly +0.44 macro.  This
script asks the next question, free and offline: HOW is the value present?

  a) co_located             a prose sentence holds both the criterion's number and >=2 of the
                            criterion's content bigrams.  The ingredients are in one sentence, so a
                            zero here is a judge/qualifier mismatch, NOT a writing-coverage loss.
  b) split                  the number is in prose, but never in a sentence that also carries the
                            criterion's subject => packaging problem.
  c) table_or_heading_only  the number appears only in a markdown table row or a heading =>
                            position / attribution problem.
  d) wrong_value            the criterion's number is absent, but a sentence carrying its subject
                            states some other number => the value was replaced, not omitted.
  e) absent_no_number       the number is nowhere in the report (control; in the baseline "report"
                            cell this should be rare by construction).
  f) no_value_token         criterion carries no number we can test (diagnostic only).
  g) weak_value_token       criterion carries only single-digit numbers (untestable lexically).

Deterministic, offline, zero API spend.  The co-location test is a LEXICAL proxy (shared character
bigrams), not entailment - it can prove ingredients are adjacent, never that the proposition is
asserted.

Run:  ms-agent/venv/bin/python _analysis/r10_zero_anatomy.py
Out:  _analysis/results/r10_zero_anatomy.json
"""

import json
import os
import re
from collections import Counter, defaultdict

B = "<HOST_WORKSPACE>"
BT = os.path.join(B, "DeepResearch Bench II", "DeepResearch-Bench-II")
RES = os.path.join(B, "_analysis", "results")
LAYER_BASELINE = os.path.join(RES, "criterion_layer_baseline.json")
JUDGE_R7 = os.path.join(BT, "result_ms_deepresearch_v2_r7.jsonl")
REPORTS = {
    "baseline": os.path.join(BT, "report_baseline", "ms_deepresearch_v2_baseline"),
    "p0v2_20": os.path.join(BT, "report_p0_cs8", "ms_deepresearch_v2_p0_v2_20"),
    "r7": os.path.join(BT, "report_r7", "ms_deepresearch_v2_r7"),
}

CJK = r"\u4e00-\u9fff"
STOP = set("的了和与是在为有以及或等中上下这那一个不也就都而对其此之从到把被所可能将要会可以对")
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")
CJK_RUN_RE = re.compile("[%s]{2,}" % CJK)
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z\-]{2,}")
TABLE_RE = re.compile(r"^\s*\|")
HEAD_RE = re.compile(r"^\s{0,3}#{1,6}\s")
SENT_SPLIT_RE = re.compile(r"[。！？!?；;\n]+")


def norm_number(tok: str) -> str:
    return tok.replace(",", "").rstrip(".")


def numbers(text: str):
    """Numeric tokens worth testing: >=2 digits, or a single digit immediately followed by a unit."""
    out = []
    for m in NUM_RE.finditer(text):
        raw = m.group(0)
        n = norm_number(raw)
        digits = n.replace(".", "")
        if len(digits) >= 2:
            out.append(n)
        else:
            tail = text[m.end():m.end() + 2]
            if re.match(r"[%％万亿]", tail):
                out.append(n)
    return out


def content_features(text: str):
    """Character bigrams of CJK runs plus Latin words - a segmenter-free content proxy."""
    feats = set()
    for run in CJK_RUN_RE.findall(text):
        for a, b in zip(run, run[1:]):
            if a not in STOP and b not in STOP:
                feats.add(a + b)
    for w in LATIN_RE.findall(text):
        feats.add(w.lower())
    return feats


def split_report(text: str):
    """(prose_sentences, table_lines, heading_lines) - tables/headings are excluded from prose."""
    prose, tables, heads = [], [], []
    for line in text.splitlines():
        if TABLE_RE.match(line):
            tables.append(line)
            continue
        if HEAD_RE.match(line):
            heads.append(line)
            continue
        for s in SENT_SPLIT_RE.split(line):
            if len(s.strip()) >= 8:
                prose.append(s)
    return prose, tables, heads


_cache = {}


def load_report(arm: str, idx) -> str:
    key = (arm, idx)
    if key not in _cache:
        p = os.path.join(REPORTS[arm], "idx-%s.md" % idx)
        try:
            _cache[key] = open(p, encoding="utf-8", errors="replace").read()
        except FileNotFoundError:
            _cache[key] = ""
    return _cache[key]


def classify(criterion: str, report_text: str):
    """Return (bucket, detail) for one zero-scored criterion against one report."""
    nums = numbers(criterion)
    strong = [n for n in nums if len(n.replace(".", "")) >= 2]
    if not strong:
        # no testable number: is the criterion's subject at least DISCUSSED in the report?
        cf0 = content_features(criterion)
        prose0, _t0, _h0 = split_report(report_text)
        best0, s0 = 0, ""
        for s in prose0:
            ov = len(content_features(s) & cf0)
            if ov > best0:
                best0, s0 = ov, s
        tag = "discussed" if best0 >= 3 else ("weak_touch" if best0 >= 1 else "absent")
        base = "no_value_token" if not nums else "weak_value_token"
        return base + "_" + tag, {"numbers": nums, "best_overlap": best0, "sentence": s0[:200]}

    cf = content_features(criterion)
    prose, tables, heads = split_report(report_text)
    prose_flat = " ".join(prose)
    table_flat = " ".join(tables)
    head_flat = " ".join(heads)

    prose_flat_nc = prose_flat.replace(",", "")
    hits_prose = [n for n in strong if n in prose_flat_nc]
    hits_table = [n for n in strong if n in table_flat.replace(",", "")]
    hits_head = [n for n in strong if n in head_flat.replace(",", "")]

    if not hits_prose and not hits_table and not hits_head:
        # is the criterion's subject discussed while SOME other number is stated there?
        for s in prose:
            if len(content_features(s) & cf) >= 2 and NUM_RE.search(s):
                return "wrong_value", {"numbers": strong, "sentence": s[:200]}
        return "absent_no_number", {"numbers": strong}

    if not hits_prose:
        return "table_or_heading_only", {"numbers": strong, "table": bool(hits_table),
                                         "heading": bool(hits_head)}

    # a number is in prose: does any one sentence also carry the criterion's subject?
    best = None
    for s in prose:
        sn = s.replace(",", "")
        if any(n in sn for n in hits_prose):
            ov = len(content_features(s) & cf)
            if best is None or ov > best[0]:
                best = (ov, s)
    if best and best[0] >= 2:
        return "co_located", {"numbers": hits_prose, "overlap": best[0], "sentence": best[1][:200]}
    return "split", {"numbers": hits_prose, "overlap": best[0] if best else 0,
                     "sentence": best[1][:200] if best else ""}


def tally(rows, arm, label):
    buckets = Counter()
    by_dim = defaultdict(Counter)
    examples = defaultdict(list)
    for r in rows:
        text = load_report(arm, r["idx"])
        b, detail = classify(r["criterion"], text)
        buckets[b] += 1
        by_dim[r["dim"]][b] += 1
        if len(examples[b]) < 3:
            examples[b].append({"idx": r["idx"], "task_id": r.get("task_id"), "dim": r["dim"],
                                "criterion": r["criterion"], "reason": (r.get("reason") or "")[:300],
                                **detail})
    total = sum(buckets.values())
    return {
        "label": label,
        "n_zeros": total,
        "buckets": {k: {"n": v, "pct": round(100.0 * v / total, 1) if total else 0.0}
                    for k, v in buckets.most_common()},
        "by_dim": {d: dict(c.most_common()) for d, c in by_dim.items()},
        "examples": {k: v for k, v in examples.items()},
    }


def main() -> int:
    out = {
        "experiment": "r10_zero_anatomy",
        "question": ("of the zero-scored criteria whose value is already in the report, is the "
                     "value co-located with the criterion's subject, split from it, buried in a "
                     "table/heading, or replaced by a different value?"),
        "method": {
            "co_location_proxy": "shared CJK character bigrams (stopword chars dropped) + Latin words; >=2 shared bigrams counts as the sentence carrying the criterion's subject",
            "numbers_tested": "numeric tokens with >=2 digits, or a single digit followed by a %/万/亿 unit",
            "excluded_from_prose": "markdown table rows (^\\s*\\|) and headings (^#{1,6} )",
            "not_entailment": "lexical only - proves ingredients are adjacent, never that the proposition is asserted",
        },
        "sources": {},
    }

    # 1) baseline: the population behind the documented "report cell" loss map
    lay = json.load(open(LAYER_BASELINE, encoding="utf-8"))
    rows = [r for r in lay["rows"] if r.get("layer") == "report" and r.get("score") == 0]
    out["sources"]["baseline_report_cell_zeros"] = tally(
        rows, "baseline", "baseline, layer=='report' (graded span IS in the report), score==0")
    out["sources"]["baseline_report_cell_zeros"]["layer_summary"] = lay.get("summary", {}).get("__all__", {})

    # 1b) p0_v2_20: the same 132 tasks at the same protocol -> a second full-set population
    lay2 = json.load(open(os.path.join(RES, "criterion_layer_p0v2_20.json"), encoding="utf-8"))
    rows2 = [r for r in lay2["rows"] if r.get("layer") == "report" and r.get("score") == 0]
    out["sources"]["p0v2_20_report_cell_zeros"] = tally(
        rows2, "p0v2_20", "p0_v2_20 (chunk-8 reports), layer=='report', score==0")
    out["sources"]["p0v2_20_report_cell_zeros"]["layer_summary"] = (
        lay2.get("summary", {}).get("__all__", {}))

    # 2) r7: every zero of our best full-set arm
    rows7 = []
    with open(JUDGE_R7, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            o = json.loads(ln)
            res = o.get("result")
            if not isinstance(res, dict) or "error" in res:
                continue
            scores = res.get("scores") or {}
            for dim, items in scores.items():
                if not isinstance(items, dict):
                    continue
                for crit, val in items.items():
                    if isinstance(val, dict) and val.get("score") == 0:
                        rows7.append({"idx": o.get("idx"), "task_id": None, "dim": dim,
                                      "criterion": crit, "reason": val.get("reason")})
    out["sources"]["r7_all_zeros"] = tally(rows7, "r7", "r7 (best full-set arm), score==0, all layers")

    b = out["sources"]["baseline_report_cell_zeros"]["buckets"]
    r = out["sources"]["r7_all_zeros"]["buckets"]
    out["readings"] = [
        "baseline report cell: co_located %s%% / split %s%% / table-or-heading-only %s%% / wrong_value %s%% / absent %s%%"
        % (b.get("co_located", {}).get("pct"), b.get("split", {}).get("pct"),
           b.get("table_or_heading_only", {}).get("pct"), b.get("wrong_value", {}).get("pct"),
           b.get("absent_no_number", {}).get("pct")),
        "r7 all zeros: co_located %s%% / split %s%% / table-or-heading-only %s%% / wrong_value %s%% / absent %s%%"
        % (r.get("co_located", {}).get("pct"), r.get("split", {}).get("pct"),
           r.get("table_or_heading_only", {}).get("pct"), r.get("wrong_value", {}).get("pct"),
           r.get("absent_no_number", {}).get("pct")),
        "a large co_located share means the zeros are judge/qualifier losses, not writing losses - "
        "no generation-side change can recover them",
        "a large split share means the ingredients are in the report but never joined in one "
        "sentence - that is what claim-per-criterion generation (P1) targets",
        "wrong_value means the value was replaced by another value: a supply/arithmetic problem (P2)",
    ]

    p = os.path.join(RES, "r10_zero_anatomy.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("wrote %s" % p)
    for k, v in out["sources"].items():
        print("\n== %s  (n=%d)" % (k, v["n_zeros"]))
        for bk, bv in v["buckets"].items():
            print("   %-24s %5d  %5.1f%%" % (bk, bv["n"], bv["pct"]))
    for line in out["readings"]:
        print("* " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
