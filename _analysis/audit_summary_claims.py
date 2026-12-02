#!/usr/bin/env python3
"""Audit the numbers quoted in `_analysis/TRANSFERABLE_SUMMARY.md` against the
artifacts on disk.

Why this exists
---------------
The summary is the deliverable a reader will quote. Every number in it came from
a command run earlier in the session, and this project has repeatedly produced
stale or mislabelled numbers (see PLAYBOOK §4: the same quantity reads 27.4 /
36.0 / 71.0 % depending on the instrument). A deliverable that quotes a number
nobody can reproduce is worse than no deliverable, so each claim below is
re-derived from the JSON/TSV artifacts and compared with what the document says.

Design rules
------------
* Claims are hard-coded (they are what the document says); artifacts are the
  source of truth. A mismatch is a FAIL, never a silent correction.
* Every claim prints its artifact path, so a reader can re-check by hand.
* Exit code 1 if anything fails, so this can gate a future re-run.

Usage
-----
    python3 _analysis/audit_summary_claims.py [--summary PATH]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
RES = os.path.join(B, "_analysis", "results")
BT = None


def _find_bench() -> str:
    """Locate the directory that holds this project's judge outputs.

    Resolution order:
      1. $DRB2_JUDGE_DIR, when it names an existing directory;
      2. ``_analysis/judge_outputs/``, shipped with this repository;
      3. a sibling clone of DeepResearch-Bench-II (the original local layout).
    """
    env = os.environ.get("DRB2_JUDGE_DIR")
    if env and os.path.isdir(env):
        return env
    local = os.path.join(HERE, "judge_outputs")
    if os.path.isdir(local) and any(
        f.startswith("result_ms_") for f in os.listdir(local)
    ):
        return local
    for name in os.listdir(B):
        if name.startswith("DeepResearch"):
            inner = os.path.join(B, name)
            for sub in os.listdir(inner):
                cand = os.path.join(inner, sub)
                if os.path.isdir(cand) and os.path.exists(
                    os.path.join(cand, "tasks_and_rubrics.jsonl")
                ):
                    return cand
    raise SystemExit(
        "judge outputs not found: set DRB2_JUDGE_DIR, or keep "
        "_analysis/judge_outputs/, or clone DeepResearch-Bench-II next to this repo"
    )


BT = _find_bench()
sys.path.insert(0, HERE)

FAILS: List[str] = []
CHECKS = 0


def check(label: str, actual: Any, expected: Any, src: str) -> None:
    global CHECKS
    CHECKS += 1
    ok = actual == expected
    if not ok:
        FAILS.append(f"{label}: artifact={actual!r} doc={expected!r}  [{src}]")
    mark = "PASS" if ok else "FAIL"
    print(f"  [{mark}] {label:<52} {actual!r:<12} (doc {expected!r})")


def pct(n: int, d: int, digits: int = 1) -> float:
    return round(100.0 * n / d, digits) if d else 0.0


# --------------------------------------------------------------------------
# 1. ledger cells (the loss map)
# --------------------------------------------------------------------------
def audit_ledger() -> None:
    print("§1 loss map (rubric_loss_ledger_*.json)")
    for lab, fname, exp in (
        (
            "baseline",
            "rubric_loss_ledger_baseline.json",
            {
                "total_scored": 9415,
                "earned": 3922,
                "report": 4395,
                "notes_only": 341,
                "bodies_only": 282,
                "nowhere": 475,
                "nowhere_net": 258,
                "share_report": 80.0,
            },
        ),
        (
            "p0_v2_20",
            "rubric_loss_ledger_p0v2_20.json",
            {
                "total_scored": 9415,
                "earned": 3842,
                "report": 4452,
                "notes_only": 340,
                "bodies_only": 337,
                "nowhere": 444,
                "nowhere_net": 205,
                "share_report": 79.9,
            },
        ),
    ):
        p = os.path.join(RES, fname)
        d = json.load(open(p, encoding="utf-8"))
        t = d["tally"]
        zero = t["zero"]
        check(f"{lab}: total_scored", d["total_scored"], exp["total_scored"], fname)
        check(f"{lab}: earned", t["earned"], exp["earned"], fname)
        check(f"{lab}: report cell", t["report"], exp["report"], fname)
        check(f"{lab}: notes_only cell", t["notes_only"], exp["notes_only"], fname)
        check(f"{lab}: bodies_only cell", t["bodies_only"], exp["bodies_only"], fname)
        check(f"{lab}: nowhere (raw)", t["nowhere"], exp["nowhere"], fname)
        check(
            f"{lab}: nowhere (net of no-token)",
            t["nowhere"] - t["no_token_nowhere"],
            exp["nowhere_net"],
            fname,
        )
        check(
            f"{lab}: report share of zeros (%)",
            pct(t["report"], zero),
            exp["share_report"],
            fname,
        )


# --------------------------------------------------------------------------
# 2. reason buckets inside the report cell
# --------------------------------------------------------------------------
def audit_buckets() -> None:
    print("§2 what the report cell actually fails on (report_cell_reasons + ledger TSV)")
    import report_cell_reasons as rcr  # noqa: E402

    for lab, rows_tsv, result_name, exp in (
        (
            "baseline",
            "ledger_baseline_rows.tsv",
            "result_ms_deepresearch_v2_baseline.jsonl",
            {
                "zeros": 4334,
                "not_stated": 2022,
                "has_related": 707,
                "format": 665,
                "citation": 123,
                "value_wrong": 28,
                "share_not_stated": 46.7,
                "share_has_related": 16.3,
                "share_value_wrong": 0.6,
            },
        ),
        (
            "p0_v2_20",
            "ledger_p0v2_20_rows.tsv",
            "result_ms_deepresearch_v2_p0_v2_20.jsonl",
            {
                "zeros": 4401,
                "not_stated": 1746,
                "has_related": 714,
                "format": 663,
                "citation": 158,
                "value_wrong": 22,
                "share_not_stated": 39.7,
                "share_has_related": 16.2,
                "share_value_wrong": 0.5,
            },
        ),
    ):
        tsv = os.path.join(RES, rows_tsv)
        judge_p = os.path.join(BT, result_name)
        reasons = rcr.load_judge(judge_p)
        counts: Dict[str, int] = {}
        zeros = 0
        for line in open(tsv, encoding="utf-8"):
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 6:
                continue
            idx, dim, lvl, sc, crit = int(parts[0]), parts[2], parts[3], parts[4], parts[5]
            if lvl != "report" or int(sc) != 0:
                continue
            zeros += 1
            reason = reasons.get((idx, dim, crit)) or reasons.get((idx, dim, " ".join(crit.split()))) or ""
            b = rcr.bucket_of(reason)
            counts[b] = counts.get(b, 0) + 1
        check(f"{lab}: report-cell zeros (score==0)", zeros, exp["zeros"], rows_tsv)
        for bucket_key, label in (
            ("not_stated", "not_stated"),
            ("has_related_no_assertion", "has_related"),
            ("format", "format"),
            ("citation", "citation"),
            ("value_wrong", "value_wrong"),
        ):
            check(f"{lab}: bucket {label}", counts.get(bucket_key, 0), exp[label], rows_tsv)
        for bucket_key, label, share_key in (
            ("not_stated", "not_stated", "share_not_stated"),
            ("has_related_no_assertion", "has_related", "share_has_related"),
            ("value_wrong", "value_wrong", "share_value_wrong"),
        ):
            check(
                f"{lab}: share {label} (%)",
                pct(counts.get(bucket_key, 0), zeros),
                exp[share_key],
                rows_tsv,
            )


# --------------------------------------------------------------------------
# 3. arm verdicts
# --------------------------------------------------------------------------
def audit_verdicts() -> None:
    print("§3 arm verdicts (arm_verdicts.json)")
    p = os.path.join(RES, "arm_verdicts.json")
    d = json.load(open(p, encoding="utf-8"))
    want = {
        # 2026-11-25: r5/r6/base6c all ran the same six tasks, and r5 -> r6 differs in one
        # file, so ("r6","r5") is the single-variable extractor test and ("base6c","baseline")
        # shows the matched reference itself ran LOW.  Both must be asserted here, otherwise
        # "+0.0616 is the extractor" would keep reproducing as if it were true.
        ("r6", "base6c"): (6, 0.0616, 0.0068, 0.1502, "SIGNED"),
        ("r5", "base6c"): (6, 0.0999, 0.0296, 0.2271, "SIGNED"),
        ("r6", "r5"): (6, -0.0383, -0.0785, -0.0024, "SIGNED"),
        ("r6", "baseline"): (6, -0.0213, -0.0673, 0.0201, "within noise"),
        ("base6c", "baseline"): (6, -0.0829, -0.2100, -0.0002, "SIGNED"),
        # 2026-11-25 12:08: base6a gained its 6th task (analysis6 idx 42), so its own level and
        # the pf comparison were re-derived with the 6-task base6a.  Both stay within noise.
        ("base6a", "baseline"): (6, -0.0085, -0.0405, 0.0239, "within noise"),
        ("pf", "base6a"): (6, -0.0186, -0.0717, 0.0213, "within noise"),
        # 2026-11-25: r6a is the SAME tree as r6 (launch_round.sh:37 -> ms-agent-r6) re-run on the
        # disjoint analysis6 subset.  Its matched reference base6a is CLEAN (-0.0085, within noise),
        # so unlike ("r6","base6c") this signed pair is NOT a low-reference artifact.  It remains a
        # replicating lead at n=6 (MDD 0.04-0.11); ("r6","r5") stays the single-variable extractor test.
        ("r6a", "base6a"): (6, 0.0422, 0.0095, 0.0772, "SIGNED"),
        ("r6a", "baseline"): (6, 0.0338, 0.0115, 0.0603, "SIGNED"),
        ("p0_v2_20", "baseline"): (132, -0.0054, -0.0217, 0.0113, "within noise"),
        # 2026-11-26: the matched chunk-8 reference closed at 132/132 (idx 106 was re-judged
        # alone), so this pair is pinned exactly.  It mixes protocols: the paired decomposition is
        # -0.0123 (protocol, "baseline_cs8" vs "baseline") + +0.0004 (arm, matched on protocol) -
        # see RUNBOOK §77 and audit_protocol() below.
        ("p0_v2_20_cs8b", "baseline"): (132, -0.0119, -0.0295, 0.0045, "within noise"),
        # 2026-11-27: r7 (the r6 tree with its prose extension off, report_tool.py:338
        # sentence_fallback=False) ran all 132 tasks and was judged at the arm protocol.  It is
        # the full-set test of the assertion worklist: the n=6 SIGNED leads do not replicate, and
        # 2 idx stayed error rows (deterministic judge validation failures), so n=130 - RUNBOOK §78.
        ("r7", "baseline_cs8"): (130, 0.0023, -0.0191, 0.0228, "within noise"),
        ("r7", "baseline"): (130, -0.0099, -0.0310, 0.0101, "within noise"),
        ("r1_full", "baseline"): (15, 0.0174, -0.0435, 0.0764, "within noise"),
        ("r5", "baseline"): (6, 0.0171, -0.0096, 0.0408, "within noise"),
    }
    inflight = {
        # arm key -> (min_n, max_abs_delta) for a pair whose judged subset is still growing.
        # Empty as of 2026-11-25: every quoted pair is now pinned exactly above.
    }
    seen = set()
    for pr in d["pairs"]:
        key = (pr["arm"], pr["ref"])
        if key in inflight:
            seen.add(key)
            min_n, max_abs = inflight[key]
            tag = f"{key[0]} vs {key[1]} (in flight)"
            check(f"{tag}: n >= {min_n}", pr["n"] >= min_n, True, "arm_verdicts.json")
            check(f"{tag}: |delta| <= {max_abs}", abs(pr["delta"]) <= max_abs, True,
                  "arm_verdicts.json")
            check(f"{tag}: verdict", pr["verdict"], "within noise", "arm_verdicts.json")
            continue
        if key not in want:
            continue
        seen.add(key)
        n, delta, lo, hi, verdict = want[key]
        tag = f"{key[0]} vs {key[1]}"
        check(f"{tag}: n", pr["n"], n, "arm_verdicts.json")
        check(f"{tag}: delta", round(pr["delta"], 4), delta, "arm_verdicts.json")
        check(f"{tag}: ci95 lo", round(pr["ci95"][0], 4), lo, "arm_verdicts.json")
        check(f"{tag}: ci95 hi", round(pr["ci95"][1], 4), hi, "arm_verdicts.json")
        check(f"{tag}: verdict", pr["verdict"], verdict, "arm_verdicts.json")
    missing = (set(want) | set(inflight)) - seen
    if missing:
        FAILS.append(f"pairs absent from arm_verdicts.json: {sorted(missing)}")
    check("pairs found / expected", len(seen), len(want) + len(inflight), "arm_verdicts.json")
    check("pre-registered floor", d["floor"], 0.023, "arm_verdicts.json")


# --------------------------------------------------------------------------
# 4. the causal-layer claim behind the signed arm
# --------------------------------------------------------------------------
def audit_transition() -> None:
    print("§4 where the +0.0616 came from (arm_transition over two ledger TSVs)")
    import arm_transition as at  # noqa: E402

    A = at.load(os.path.join(RES, "ledger_base6c_rows.tsv"))
    Bp = at.load(os.path.join(RES, "ledger_r6_rows.tsv"))
    allk = set(A) | set(Bp)
    # zeros-only TSVs: absence means "earned", presence means the cell it fell in
    A = {k: (A[k][0] if k in A else "(earned)", 0 if k in A else 1) for k in allk}
    Bp = {k: (Bp[k][0] if k in Bp else "(earned)", 0 if k in Bp else 1) for k in allk}
    gained = [k for k in allk if A[k][1] == 0 and Bp[k][1] == 1]
    lost = [k for k in allk if A[k][1] == 1 and Bp[k][1] == 0]
    check("criteria compared", len(allk), 399, "arm_transition")
    check("b gained", len(gained), 68, "arm_transition")
    check("b lost", len(lost), 34, "arm_transition")
    gf = at.breakdown([A[k][0] for k in gained])
    check("gained: a had it in report", gf.get("report", 0), 59, "arm_transition")
    check("gained: a had it in notes_only", gf.get("notes_only", 0), 2, "arm_transition")
    check("gained: a had it in nowhere", gf.get("nowhere", 0), 7, "arm_transition")
    check(
        "gained share already in a's report (%)",
        pct(gf.get("report", 0), len(gained)),
        86.8,
        "arm_transition",
    )
    lf = at.breakdown([Bp[k][0] for k in lost])
    check("lost: b had it in report", lf.get("report", 0), 27, "arm_transition")
    check("lost: b had it in nowhere", lf.get("nowhere", 0), 7, "arm_transition")


def audit_dimension() -> None:
    print("§2b the signed win is a dimension effect (arm_transition, per dimension)")
    import re as _re  # noqa: E402

    import arm_transition as at  # noqa: E402

    Araw = at.load(os.path.join(RES, "ledger_base6c_rows.tsv"))
    Braw = at.load(os.path.join(RES, "ledger_r6_rows.tsv"))
    allk = set(Araw) | set(Braw)
    A = {k: (Araw[k][0] if k in Araw else "(earned)", 0 if k in Araw else 1) for k in allk}
    Bp = {k: (Braw[k][0] if k in Braw else "(earned)", 0 if k in Braw else 1) for k in allk}
    gained = [k for k in allk if A[k][1] == 0 and Bp[k][1] == 1]
    lost = [k for k in allk if A[k][1] == 1 and Bp[k][1] == 0]

    expected = {
        "info_recall": (331, 48, 23, 25),
        "analysis": (54, 10, 10, 0),
        "presentation": (14, 10, 1, 9),
    }
    for dim, (n, g, l, net) in expected.items():
        check(f"{dim}: criteria", sum(1 for k in allk if k[1] == dim), n, "ledger TSVs")
        gg = sum(1 for k in gained if k[1] == dim)
        ll = sum(1 for k in lost if k[1] == dim)
        check(f"{dim}: gained", gg, g, "ledger TSVs")
        check(f"{dim}: lost", ll, l, "ledger TSVs")
        check(f"{dim}: net", gg - ll, net, "ledger TSVs")
    check(
        "gained criteria containing a digit",
        sum(1 for k in gained if _re.search(r"\d", k[2])),
        3,
        "ledger TSVs",
    )
    # the trap: the ledger's sc column is {-1, 0} for non-earned rows, and -1 means
    # "judged wrong/misleading".  An ad-hoc filter on the RAW score with `sc == 0`
    # silently drops those rows and undercounts the win.
    check(
        "criteria stored with sc = -1 in the reference ledger",
        sum(1 for k in Araw if Araw[k][1] == -1),
        3,
        "ledger_base6c_rows.tsv",
    )
    raw_gained = [k for k in allk if k in Araw and Araw[k][1] == 0 and k not in Braw]
    check("gained if you filter the raw sc with '== 0' (the trap)", len(raw_gained), 67, "ledger TSVs")


def audit_ledger_shape() -> None:
    print("§2c ledger shape: two zeros-only dumps are not a shared population")
    import arm_transition as at  # noqa: E402

    Araw = at.load(os.path.join(RES, "ledger_base6c_rows.tsv"))
    Braw = at.load(os.path.join(RES, "ledger_r6_rows.tsv"))
    check("base6c ledger rows", len(Araw), 365, "ledger_base6c_rows.tsv")
    check("r6 ledger rows", len(Braw), 331, "ledger_r6_rows.tsv")
    check("criteria zero in at least one arm (union)", len(set(Araw) | set(Braw)), 399, "ledger TSVs")
    check("criteria zero in both arms (shared)", len(set(Araw) & set(Braw)), 297, "ledger TSVs")
    check("gained (zero in base6c only)", len(set(Araw) - set(Braw)), 68, "ledger TSVs")
    check("lost (zero in r6 only)", len(set(Braw) - set(Araw)), 34, "ledger TSVs")


def audit_advisor_report() -> None:
    """Audit the numbers in `_analysis/REPORT_TO_ADVISOR.md` (the plain-language
    deliverable).  Two kinds of claim:

    (a) re-derived here from the ledger JSON, and
    (b) already re-derived by the groups above, checked only for presence in the
        document (so the document cannot drift away from an audited number).
    """
    print("§3 the plain-language report: cell shares re-derived, audited numbers present")
    doc = os.path.join(HERE, "REPORT_TO_ADVISOR.md")
    text = open(doc, encoding="utf-8").read()
    d = json.load(open(os.path.join(RES, "rubric_loss_ledger_baseline.json"), encoding="utf-8"))
    t = d["tally"]
    zero = t["zero"]
    net = t["nowhere"] - t["no_token_nowhere"]
    for lab, val, exp in (
        ("report cell share of zeros (%)", pct(t["report"], zero), 80.0),
        ("notes_only share of zeros (%)", pct(t["notes_only"], zero), 6.2),
        ("bodies_only share of zeros (%)", pct(t["bodies_only"], zero), 5.1),
        ("nowhere share of zeros (%)", pct(t["nowhere"], zero), 8.6),
    ):
        check(lab, val, exp, "rubric_loss_ledger_baseline.json")
    check("nowhere net of no-token criteria", net, 258, "rubric_loss_ledger_baseline.json")
    check(
        "nowhere net as a share of the macro total (%)",
        round(100.0 * net / d["total_scored"], 1),
        2.7,
        "rubric_loss_ledger_baseline.json",
    )
    # (b) numbers that the groups above already re-derive from artifacts
    for needle, where in (
        ("80.0%", "ledger cell share (this group)"),
        ("43.5%", "layer share, criterion_layer_baseline.json"),
        ("43.6%", "p0_v2_20 layer replication"),
        ("346", "compliance cell, baseline"),
        ("353", "compliance cell, p0_v2_20"),
        ("8.92", "compliance cell share, baseline"),
        ("9.10", "compliance cell share, p0_v2_20"),
        ("+0.00026", "value of one criterion"),
        ("0.023", "noise floor for a 6-task arm"),
        ("0.028", "judge sd"),
        ("88", "criteria needed to move the floor"),
        ("46.7%", "bucket not_stated (audit_buckets)"),
        ("16.3%", "bucket has_related (audit_buckets)"),
        ("15.3%", "bucket format"),
        ("0.6%", "bucket value_wrong (audit_buckets)"),
        ("+0.062", "r6 verdict (audit_verdicts)"),
        ("+0.0422", "r6a vs base6a (audit_verdicts)"),
        ("+0.0338", "r6a vs baseline (audit_verdicts)"),
        ("−0.0119", "p0_v2_20_cs8b vs baseline n=132 (audit_verdicts)"),
        ("−0.0123", "protocol effect, baseline_cs8 vs baseline (audit_protocol)"),
        ("+0.0004", "protocol-matched p0_v2_20 delta (audit_protocol)"),
        ("+0.0023", "r7 vs baseline_cs8 n=130 (audit_verdicts)"),
        ("−0.0099", "r7 vs baseline n=130 (audit_verdicts)"),
        ("27.1%", "assertion rate, evidence-list family closed (audit_r8_offline)"),
        ("+25", "r6 info_recall net (audit_dimension)"),
        ("182", "external comparison"),
        ("4.7%", "external comparison share"),
        ("+0.047", "external comparison points"),
    ):
        check(f"report quotes {needle}", needle in text, True, where)


def audit_external_gap() -> None:
    """The external-comparison cell — the one claim that used to have no artifact
    behind it — re-derived from `_analysis/results/external_gap.json`.

    Definition the documents quote:
      forward = we miss the quoted span AND >= 5 of the 7 third-party sets state it
      reverse = we state the span AND <= 1 of the 7 states it   (the K = 6 cell)

    The forward cell and the presentation asymmetry reproduce exactly; the reverse
    *total* does not reproduce the original one-off figure (50), so the documents
    were corrected to the reproducible 46 / 3.96:1 (see RUNBOOK §"Correction
    2026-11-25" and PLAYBOOK §7z).
    """
    print("§4 the external-comparison cell: re-derived, not string-matched")
    d = json.load(open(os.path.join(RES, "external_gap.json"), encoding="utf-8"))
    check("task universe", d["task_universe"], 132, "external_gap.json")
    check("third-party families", len(d["frameworks"]), 7, "external_gap.json")
    check(
        "criteria with spans (denominator)",
        d["total_criteria_denominator"],
        3880,
        "external_gap.json",
    )
    cells = {(int(c["K"]), bool(c["strict"])): c for c in d["arms"]["baseline"]["cells"]}
    fwd = cells[(5, False)]
    rev = cells[(6, False)]
    check("forward: we miss, >=5/7 state it", fwd["we_absent_others_present"], 182,
          "external_gap.json K=5 all")
    check("forward dims info_recall", fwd["dims"]["info_recall"], 107, "external_gap.json K=5")
    check("forward dims analysis", fwd["dims"]["analysis"], 30, "external_gap.json K=5")
    check("forward dims presentation", fwd["dims"]["presentation"], 45, "external_gap.json K=5")
    check(
        "forward share of the criteria universe (%)",
        pct(fwd["we_absent_others_present"], 3880, 2),
        4.69,
        "external_gap.json K=5",
    )
    check(
        "forward points (one criterion = 1/3880)",
        round(fwd["we_absent_others_present"] / 3880, 4),
        0.0469,
        "external_gap.json K=5",
    )
    check("reverse: we state, <=1/7 state it", rev["we_present_others_absent"], 46,
          "external_gap.json K=6 all")
    check("reverse dims info_recall", rev["dims_rev"]["info_recall"], 33, "external_gap.json K=6")
    check("reverse dims analysis", rev["dims_rev"]["analysis"], 11, "external_gap.json K=6")
    check("reverse dims presentation", rev["dims_rev"]["presentation"], 2, "external_gap.json K=6")
    check(
        "presentation asymmetry (forward : reverse)",
        round(fwd["dims"]["presentation"] / rev["dims_rev"]["presentation"], 1),
        22.5,
        "external_gap.json",
    )
    check(
        "total asymmetry (forward : reverse)",
        round(fwd["we_absent_others_present"] / rev["we_present_others_absent"], 2),
        3.96,
        "external_gap.json",
    )
    # The four documents state this finding in prose.  Pin the corrected wording
    # down: an earlier rewrite of REPORT_TO_ADVISOR.md silently dropped the whole
    # finding, and the reverse total (50 -> 46, 3.6:1 -> 3.96:1) went unnoticed for
    # longer because nothing checked the documents at all.
    docs = [
        ("REPORT_TO_ADVISOR.md", ["182 条（4.7%）", "46 条", "4.0 : 1", "22.5 : 1"]),
        ("RUNBOOK_rounds.md", ["Correction (2026-11-25", "182 : 46 = 3.96 : 1"]),
        ("TRANSFERABLE_OPTIMIZATIONS.md", ["46 (1.2%)", "182 : 46 = 3.96 : 1"]),
        ("TRANSFERABLE_PLAYBOOK.md", ["46 (1.2%)", "3.96 : 1"]),
        ("TRANSFERABLE_SUMMARY.md", ["182 (4.7 % = +0.047)", "3.96 : 1", "22.5 : 1"]),
    ]
    for name, needles in docs:
        text = open(os.path.join(HERE, name), encoding="utf-8").read()
        for needle in needles:
            check(f"{name} quotes {needle!r}", needle in text, True, name)


def audit_retraction() -> None:
    """The r6 headline was retracted on 2026-11-25 (the +0.0616 came from a low
    reference arm).  The retraction is now part of the deliverable, so it must stay
    quotable: if a rewrite drops it, this audit fails instead of the claim quietly
    reappearing as fact."""
    print("§3c retraction of the r6 headline (docs)")
    docs = [
        ("TRANSFERABLE_SUMMARY.md",
         ["Retraction (2026-11-25", "−0.0383", "−0.0829", "null / negative"]),
        ("REPORT_TO_ADVISOR.md",
         ["参照臂太低", "−0.038", "参照臂自己低 0.083"]),
        ("RUNBOOK_rounds.md",
         ["The signed win was a low reference arm", "−0.0383", "Superseded by §73"]),
        ("TRANSFERABLE_PLAYBOOK.md",
         ["Check the reference arm's own level before you believe any delta", "−0.0383"]),
        ("TRANSFERABLE_OPTIMIZATIONS.md",
         ["price the reference first", "−0.0829"]),
    ]
    for name, needles in docs:
        text = open(os.path.join(HERE, name), encoding="utf-8").read()
        for needle in needles:
            check(f"{name} quotes {needle!r}", needle in text, True, name)


def audit_subset_levels() -> None:
    """The matched-subset levels behind the "do not compare 6-task arms to 0.4223"
    sentence in REPORT_TO_ADVISOR.md, re-derived from
    `_analysis/results/subset_levels.json` (produced by `_analysis/subset_levels.py`).

    The anchor's own level on the two subsets the cheap arms actually ran is the number
    that makes an absolute arm score uninterpretable: 0.3704 on comply6 and 0.2624 on
    analysis6 against 0.4223 over all 132 tasks, i.e. both subsets are 5-16 pp harder.
    """
    print("§3d matched-subset levels (artifact, not prose)")
    d = json.load(open(os.path.join(RES, "subset_levels.json"), encoding="utf-8"))
    b = d["arms"]["baseline"]
    check("baseline all-task macro", b["all"]["macro"], 0.4223, "subset_levels.json")
    check("baseline all-task n", b["all"]["n"], 132, "subset_levels.json")
    check("baseline comply6 macro", b["comply6"]["macro"], 0.3704, "subset_levels.json")
    check("baseline analysis6 macro", b["analysis6"]["macro"], 0.2624, "subset_levels.json")
    check("comply6 gap (pp)", round((b["comply6"]["macro"] - b["all"]["macro"]) * 100, 1),
          -5.2, "subset_levels.json")
    check("analysis6 gap (pp)",
          round((b["analysis6"]["macro"] - b["all"]["macro"]) * 100, 1),
          -16.0, "subset_levels.json")
    a = open(os.path.join(HERE, "REPORT_TO_ADVISOR.md"), encoding="utf-8").read()
    for needle in ("0.3704", "0.2624", "比它的 132 题总均分 0.4223 低 5.2 个百分点"):
        check(f"REPORT_TO_ADVISOR.md quotes {needle!r}", needle in a, True,
              "REPORT_TO_ADVISOR.md")
    s = open(os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"), encoding="utf-8").read()
    for needle in ("A six-task arm's absolute score is not comparable to the 132-task total",
                   "comply6 [2,22,43,47,68,78]",
                   "0.2624"):
        check(f"TRANSFERABLE_SUMMARY.md quotes {needle!r}", needle in s, True,
              "TRANSFERABLE_SUMMARY.md")


def audit_not_stated_taxonomy() -> None:
    """The hand-read classification of the `report`-cell `not_stated` bucket, re-derived from
    `_analysis/results/not_stated_taxonomy_baseline.json` (material printed by
    `_analysis/not_stated_probe.py`).

    The bucket is the biggest single reason inside the biggest loss cell (415 of 1687 report-cell
    criteria; 80 % of all zero-scored criteria live in that cell), so its mechanism split is a
    load-bearing claim for every writing-side recommendation. It is also the claim a lexical
    detector cannot make, which is why it is asserted here rather than instrumented.
    """
    print("§3e not_stated taxonomy (artifact, not prose)")
    d = json.load(open(os.path.join(RES, "not_stated_taxonomy_baseline.json"), encoding="utf-8"))
    u = d["universe"]
    check("scored criteria", u["all_rows"], 3880, "not_stated_taxonomy_baseline.json")
    check("report-cell criteria", u["report_cell_rows"], 1687, "not_stated_taxonomy_baseline.json")
    check("report-cell not_stated criteria", u["report_cell_zeros_bucket_not_stated"], 415,
          "not_stated_taxonomy_baseline.json")
    check("sample size", d["sample_n"], 20, "not_stated_taxonomy_baseline.json")
    want = {"entity_absent": (7, 35.0), "attribute_missing": (6, 30.0),
            "enumeration_partial": (3, 15.0), "value_not_computed": (2, 10.0),
            "naming_or_precision": (2, 10.0)}
    got = {t["key"]: (t["n"], t["pct"]) for t in d["taxonomy"]}
    check("taxonomy keys", sorted(got), sorted(want), "not_stated_taxonomy_baseline.json")
    for k, (n, pct) in want.items():
        check(f"{k} n", got.get(k, (None, None))[0], n, "not_stated_taxonomy_baseline.json")
        check(f"{k} pct", got.get(k, (None, None))[1], pct, "not_stated_taxonomy_baseline.json")
    check("sample accounts for every criterion", sum(n for n, _ in want.values()), 20,
          "not_stated_taxonomy_baseline.json")
    for name in ("RUNBOOK_rounds.md", "TRANSFERABLE_OPTIMIZATIONS.md"):
        t = open(os.path.join(HERE, name), encoding="utf-8").read()
        for needle in ("_analysis/not_stated_probe.py", "not_stated_taxonomy_baseline.json",
                       "entity_absent", "35.0 %", "30.0 %", "15.0 %"):
            check(f"{name} quotes {needle!r}", needle in t, True, name)


def audit_mention_context() -> None:
    """§75 / §7ak / §4q - the structural census, and the ceiling it implies."""
    src = os.path.join(HERE, "results", "mention_context_baseline.json")
    d = json.load(open(src, encoding="utf-8"))
    gap, ctl = d["buckets"]["0"], d["buckets"]["1"]
    check("mention_context gap n", sum(gap.values()), 732, src)
    check("mention_context gap prose", gap["prose"], 448, src)
    check("mention_context gap bullet", gap["bullet"], 75, src)
    check("mention_context gap table", gap["table"], 135, src)
    check("mention_context gap heading", gap["heading"], 74, src)
    check("mention_context ctl n", sum(ctl.values()), 808, src)
    check("mention_context ctl prose", ctl["prose"], 561, src)
    check("mention_context ctl bullet", ctl["bullet"], 39, src)
    check("mention_context ctl table", ctl["table"], 98, src)
    check("mention_context ctl heading", ctl["heading"], 110, src)
    excess = 100.0 * ((gap["bullet"] + gap["table"]) / sum(gap.values())
                      - (ctl["bullet"] + ctl["table"]) / sum(ctl.values()))
    check("mention_context container excess pp", round(excess, 2), 11.73, "arithmetic")
    crit = round(excess / 100.0 * sum(gap.values()))
    check("mention_context criteria at stake (rounded)", crit, 86, "arithmetic")
    # convention: round the criterion count first, then convert at 1 criterion = +0.00026.
    check("mention_context ceiling (rounded)", round(crit * 0.00026, 4), 0.0224, "arithmetic")
    for name in ("RUNBOOK_rounds.md", "TRANSFERABLE_PLAYBOOK.md",
                 "TRANSFERABLE_OPTIMIZATIONS.md", "TRANSFERABLE_SUMMARY.md"):
        txt = open(os.path.join(HERE, name), encoding="utf-8").read()
        for needle in ("mention_context", "11.73", "0.0224"):
            check(f"{name} quotes {needle!r}", needle in txt, True, name)


# --------------------------------------------------------------------------
# 13. the judging-protocol anchor (arm_verdicts_protocol.json)
# --------------------------------------------------------------------------
def audit_protocol() -> None:
    """`baseline_cs8` is the SAME 132 baseline reports judged at the arm protocol
    (`--chunk_size 8 --max_workers 1`) instead of the shipped `--chunk_size 25`.  It
    separates the protocol from the intervention:

      * ("baseline_cs8","baseline")      - the pure protocol effect: signed but below
        the 0.023 floor, i.e. the protocol is worth more than most arms we ran.
      * ("p0_v2_20_cs8b","baseline_cs8") - the protocol-matched arm delta: a null.
        So the -0.0119 in ("p0_v2_20_cs8b","baseline") is -0.0123 protocol + +0.0004
        arm, and the two must not be reported as one number about the arm.
    """
    print("§13 judging-protocol anchor (arm_verdicts_protocol.json)")
    p = os.path.join(RES, "arm_verdicts_protocol.json")
    d = json.load(open(p, encoding="utf-8"))
    want = {
        # 2026-11-26: closed at 132/132 after idx 106 (the last error row) was re-judged alone.
        # 25 rows were judged through the old local proxy at 127.0.0.1:7890, 107 direct - same
        # chunk_size, judge code, endpoint and model; only the local network path differs.
        ("baseline_cs8", "baseline"): (132, -0.0123, -0.0202, -0.0047, "signed-but-below-floor"),
        ("p0_v2_20_cs8b", "baseline_cs8"): (132, 0.0004, -0.0175, 0.0177, "within noise"),
    }
    seen = set()
    got = {}
    for pr in d["pairs"]:
        key = (pr["arm"], pr["ref"])
        if key not in want:
            continue
        seen.add(key)
        got[key] = pr
        n, delta, lo, hi, verdict = want[key]
        tag = f"{key[0]} vs {key[1]}"
        check(f"{tag}: n", pr["n"], n, "arm_verdicts_protocol.json")
        check(f"{tag}: delta", round(pr["delta"], 4), delta, "arm_verdicts_protocol.json")
        check(f"{tag}: ci95 lo", round(pr["ci95"][0], 4), lo, "arm_verdicts_protocol.json")
        check(f"{tag}: ci95 hi", round(pr["ci95"][1], 4), hi, "arm_verdicts_protocol.json")
        check(f"{tag}: verdict", pr["verdict"], verdict, "arm_verdicts_protocol.json")
    missing = set(want) - seen
    if missing:
        FAILS.append(f"pairs absent from arm_verdicts_protocol.json: {sorted(missing)}")
    check("protocol pairs found / expected", len(seen), len(want), "arm_verdicts_protocol.json")
    check("pre-registered floor (protocol)", d["floor"], 0.023, "arm_verdicts_protocol.json")
    # The two deltas are paired mean differences over the same 132 idx, so they must add
    # exactly to the ("p0_v2_20_cs8b","baseline") figure pinned in audit_verdicts().
    if len(got) == len(want):
        total = round(got[("baseline_cs8", "baseline")]["delta"]
                      + got[("p0_v2_20_cs8b", "baseline_cs8")]["delta"], 4)
        check("decomposition: protocol + arm = cs8b vs baseline", total, -0.0119,
              "arm_verdicts_protocol.json + arm_verdicts.json")


def audit_r8_offline() -> None:
    """The evidence-list family was closed by a FREE offline measurement, not by an arm:
    the reporter asserts ~27% of the numeric claims it is handed, flat in list length, and the
    best recover-more variant is worth +0.001-0.005 on the score - far below the 0.023 floor.
    Artifact: results/r8_offline_validation.json (produced by r8_offline_check.py).
    """
    print("§14 offline closure of the evidence-list family (r8_offline_validation.json)")
    p = os.path.join(RES, "r8_offline_validation.json")
    d = json.load(open(p, encoding="utf-8"))
    src = "r8_offline_validation.json"
    cov = d["coverage"]
    check("criteria with numbers (per variant)", cov["orig30"]["criteria_with_numbers"], 3427, src)
    check("orig30 all-token rate", cov["orig30"]["all_tokens_rate"], 73.0, src)
    check("orig30 any-token rate", cov["orig30"]["any_token_rate"], 91.8, src)
    check("orig30 claims", cov["orig30"]["claims"], 21603, src)
    check("orig60 all-token rate", cov["orig60"]["all_tokens_rate"], 74.6, src)
    check("orig60 vs orig30 coverage gain (pp)",
          round(cov["orig60"]["all_tokens_rate"] - cov["orig30"]["all_tokens_rate"], 1), 1.6, src)
    check("orig60 any-token rate", cov["orig60"]["any_token_rate"], 92.6, src)
    check("orig60 claims", cov["orig60"]["claims"], 33124, src)
    check("rec30 all-token rate (the rejected r8 design)", cov["rec30"]["all_tokens_rate"], 72.3, src)
    check("tab30 all-token rate", cov["tab30"]["all_tokens_rate"], 72.9, src)
    check("the recovery is a regression, not a gain",
          cov["rec30"]["all_tokens_rate"] < cov["orig30"]["all_tokens_rate"], True, src)
    ch = d["churn"]
    check("churn: orig30 claims", ch["orig30_claims"], 21603, src)
    check("churn: claims lost", ch["claims_lost"], 4769, src)
    check("churn: claims gained", ch["claims_gained"], 4597, src)
    check("churn: displaced % of original", ch["displaced_pct_of_original"], 22.1, src)
    ig = d["recovery_applied"]
    check("recovery: lines added", ig["added_lines"], 8930, src)
    check("recovery: table rows added", ig["table_rows_added"], 1805, src)
    check("recovery: non-verbatim lines (must be 0)", ig["non_verbatim_after_whitespace_normalisation"],
          0, src)
    a = d["assertion_rate_r7_reports"]
    check("assertion: tasks", a["tasks"], 132, src)
    check("assertion: mean claims per task", a["mean_claims"], 163.7, src)
    check("assertion: numeric claims", a["numeric_claims"], 21590, src)
    check("assertion: asserted", a["asserted"], 5861, src)
    check("assertion rate % (contaminated instrument; see audit_assertion_instrument)",
          a["assertion_rate"], 27.1, src)
    check("assertion: pearson(claims, rate)", a["pearson_claims_vs_rate"], 0.105, src)
    check("assertion: quintile rates",
          [q["rate"] for q in a["by_quintile"]], [22.8, 26.0, 29.3, 26.8, 28.8], src)
    check("assertion: the rate is flat across quintiles (max-min < 8pp)",
          max(q["rate"] for q in a["by_quintile"]) - min(q["rate"] for q in a["by_quintile"]) < 8.0,
          True, src)


def audit_r9() -> None:
    """The writer side was tested CHEAPLY (no Tavily spend) by replaying the reporter alone on
    persisted notes.  Both writer-side fixes are null: a fair-representation assertion worklist
    is a correctness fix with no measurable score effect at n=4, and a coverage gate plus
    reflection repair raises the FALSIFIED metric while destroying the validated one.
    Artifacts: results/r9_v1_worklist.json, results/r9_worklist_before_all.json,
    results/r9_worklist_after_all.json, results/r9_coverage_gate_check.json.
    See RUNBOOK_rounds.md §80.
    """
    print("§15 writer-side closure: worklist fairness and the coverage gate (r9)")
    src = "r9_v1_worklist.json"
    d = json.load(open(os.path.join(RES, "r9_v1_worklist.json"), encoding="utf-8"))
    rows = d["rows"]
    check("r9 paired tasks", [r["task"] for r in rows],
          ["task7", "task13", "task19", "task89"], src)
    dl = [r["deltas"]["v1_minus_v0"] for r in rows]
    check("r9 per-task V1-V0 deltas", dl, [0, -6, 0, 4], src)
    check("r9 mean V1-V0", round(sum(dl) / len(dl), 1), -0.5, src)
    srt = sorted(dl)
    check("r9 median V1-V0", (srt[1] + srt[2]) / 2, 0, src)
    check("r9 noise floor (points)", d["noise_floor"]["max_abs"], 1, src)
    ce = d["ceiling_analysis_cs8"]
    check("r9 class A (commit_chapter TypeError) n",
          ce["class_A_commit_chapter_typeerror"]["n"], 14, src)
    check("r9 class A paired delta", ce["class_A_commit_chapter_typeerror"]["delta"], 2.0, src)
    check("r9 class A t", ce["class_A_commit_chapter_typeerror"]["t"], 1.58, src)
    check("r9 class B (never called the worklist) n",
          ce["class_B_never_called_worklist"]["n"], 8, src)
    check("r9 class B paired delta", ce["class_B_never_called_worklist"]["delta"], -1.25, src)
    check("r9 class C paired delta", ce["class_C_other"]["delta"], -0.81, src)
    check("r9 all paired delta", ce["all"]["delta"], -0.53, src)
    src2 = "r9_worklist_{before,after}_all.json"
    b = json.load(open(os.path.join(RES, "r9_worklist_before_all.json"), encoding="utf-8"))
    a = json.load(open(os.path.join(RES, "r9_worklist_after_all.json"), encoding="utf-8"))
    check("r9 task13 facts listed before", b["task13"]["facts_listed"], 159, src2)
    check("r9 task13 facts omitted before", b["task13"]["facts_omitted"], 533, src2)
    check("r9 task13 notes reached before", b["task13"]["notes_reached"], 13, src2)
    check("r9 task13 facts listed after", a["task13"]["facts_listed"], 151, src2)
    check("r9 task13 notes reached after", a["task13"]["notes_reached"], 57, src2)
    check("r9 task7 unchanged (budget non-binding there)",
          a["task7"]["facts_listed"] - b["task7"]["facts_listed"], 0, src2)
    check("r9 notes reached before (probed tasks)",
          sum(v["notes_reached"] for v in b.values()), 182, src2)
    check("r9 notes reached after (probed tasks)",
          sum(v["notes_reached"] for v in a.values()), 299, src2)
    check("r9 notes holding claims but still unreached",
          sum(1 for v in a.values() if v["n_notes_with_claims"] - v["notes_reached"] > 0), 0, src2)
    src3 = "r9_coverage_gate_check.json"
    c = json.load(open(os.path.join(RES, "r9_coverage_gate_check.json"), encoding="utf-8"))
    s = c["summary"]
    check("r9 gate: tasks revised", s["tasks_with_revision"], 6, src3)
    check("r9 gate: coverage before", round(s["coverage_before_mean"], 4), 0.241, src3)
    check("r9 gate: coverage after", round(s["coverage_after_mean"], 4), 0.2543, src3)
    check("r9 gate: coverage delta", round(s["coverage_delta_mean"], 4), 0.0133, src3)
    check("r9 gate: span recall before", round(s["span_recall_before_mean"], 4), 0.2866, src3)
    check("r9 gate: span recall after", round(s["span_recall_after_mean"], 4), 0.2483, src3)
    check("r9 gate: span recall delta", round(s["span_recall_delta_mean"], 4), -0.0383, src3)
    t16 = [t for t in c["per_task"] if t["task"] == "task16+"][0]
    check("r9 gate: task16+ recall before",
          round(t16["span_recall_before"]["ALL"]["recall"], 4), 0.2356, src3)
    check("r9 gate: task16+ recall after",
          round(t16["span_recall_after"]["ALL"]["recall"], 4), 0.0057, src3)
    check("r9 gate: tokens", s["total_tokens"], 168139, src3)
    doc = open(os.path.join(HERE, "REPORT_TO_ADVISOR.md"), encoding="utf-8").read()
    for needle, what in (("299/301", "the writer-side worklist coverage (audit_r9)"),
                         ("−0.5", "the writer-side paired mean (audit_r9)")):
        check(f"advisor report quotes {what}", needle in doc, True, "REPORT_TO_ADVISOR.md")


def audit_r10() -> None:
    """Where the 80% "report cell" actually goes - a free lexical anatomy of the zeros.

    RUNBOOK §81. Artifact: results/r10_zero_anatomy.json (produced by r10_zero_anatomy.py,
    offline, zero API). The section's point is a NEGATIVE funding decision: claim-per-criterion
    generation (P1) can only target split + table_or_heading_only, which is ~4% of the zeros in
    all three populations - an order of magnitude short of the 0.023 floor - while the dominant
    bucket is a proposition the report discusses but never states, and the second bucket is
    same-sentence co-location still scored 0 (judge strictness).
    """
    print("§16 zero anatomy: what the report cell is made of (r10_zero_anatomy.json)")
    p = os.path.join(RES, "r10_zero_anatomy.json")
    d = json.load(open(p, encoding="utf-8"))
    src = "r10_zero_anatomy.json"
    S = d["sources"]
    base = S["baseline_report_cell_zeros"]
    check("r10 baseline report-cell zeros", base["n_zeros"], 824, src)
    check("r10 baseline discussed-but-unstated", base["buckets"]["no_value_token_discussed"]["n"], 536, src)
    check("r10 baseline co_located (judge strictness)", base["buckets"]["co_located"]["n"], 149, src)
    check("r10 baseline wrong_value (supply/arithmetic)", base["buckets"]["wrong_value"]["n"], 64, src)
    check("r10 baseline split", base["buckets"]["split"]["n"], 19, src)
    check("r10 baseline table/heading only", base["buckets"]["table_or_heading_only"]["n"], 13, src)
    p0 = S["p0v2_20_report_cell_zeros"]
    check("r10 p0_v2_20 report-cell zeros", p0["n_zeros"], 877, src)
    check("r10 p0_v2_20 discussed-but-unstated", p0["buckets"]["no_value_token_discussed"]["n"], 521, src)
    check("r10 p0_v2_20 co_located", p0["buckets"]["co_located"]["n"], 172, src)
    r7 = S["r7_all_zeros"]
    check("r10 r7 all zeros", r7["n_zeros"], 5404, src)
    check("r10 r7 discussed-but-unstated", r7["buckets"]["no_value_token_discussed"]["n"], 3122, src)
    check("r10 r7 co_located", r7["buckets"]["co_located"]["n"], 1585, src)

    def p1_share(s: dict) -> float:
        b = s["buckets"]
        n = s["n_zeros"]
        return round(100.0 * (b.get("split", {}).get("n", 0)
                              + b.get("table_or_heading_only", {}).get("n", 0)) / n, 1)

    check("r10 P1-targetable share, baseline (%)", p1_share(base), 3.9, src)
    check("r10 P1-targetable share, p0_v2_20 (%)", p1_share(p0), 3.6, src)
    check("r10 P1-targetable share, r7 (%)", p1_share(r7), 3.8, src)
    check("r10 the P1 target is <5% of the zeros in every population",
          all(p1_share(s) < 5.0 for s in (base, p0, r7)), True, src)
    check("r10 the dominant bucket is the same in every population (discussed-but-unstated)",
          sorted(((base["buckets"]["no_value_token_discussed"]["pct"],
                   p0["buckets"]["no_value_token_discussed"]["pct"],
                   r7["buckets"]["no_value_token_discussed"]["pct"])))[-1] < 70.0,
          True, src)


def audit_r11() -> None:
    """§17 the measurement made defensible: paired same-protocol reference, achieved MDD,
    and the judge-strictness disclosure.

    RUNBOOK §82. Artifact: results/r11_measurement.json (produced by r11_measurement.py,
    offline, zero API). The result the section is built on: the chunk-8 vs chunk-25 protocol
    shift (-0.0123, same 132 reports re-judged) is the only full-set SIGNED effect in the
    project, while every arm delta sits inside its own MDD80.
    """
    print("§17 measurement defensibility (r11_measurement.json)")
    p = os.path.join(RES, "r11_measurement.json")
    d = json.load(open(p, encoding="utf-8"))
    src = "r11_measurement.json"
    pre = d["pre_registered"]
    check("r11 pre-registered floor", pre["floor"], 0.023, src)
    check("r11 pre-registered MDD at n=132", pre["mdd_at_132_tasks"], 0.0236, src)
    rows = {(r["arm"], r["ref"]): r for r in d["pairs"]}

    def pair(arm: str, ref: str, n: int, delta: float, sd: float, mdd: float) -> dict:
        r = rows[(arm, ref)]
        check(f"r11 {arm} vs {ref}: n", r["n"], n, src)
        check(f"r11 {arm} vs {ref}: delta", round(r["delta"], 4), delta, src)
        check(f"r11 {arm} vs {ref}: sd(delta)", round(r["sd_delta"], 4), sd, src)
        check(f"r11 {arm} vs {ref}: MDD80", round(r["mdd80"], 4), mdd, src)
        return r

    proto = pair("baseline_cs8", "baseline", 132, -0.0123, 0.0464, 0.0113)
    matched = pair("p0_v2_20_cs8b", "baseline_cs8", 132, 0.0004, 0.1000, 0.0244)
    r7 = pair("r7", "baseline_cs8", 130, 0.0023, 0.1242, 0.0305)
    lead = pair("r6a", "base6a", 6, 0.0422, 0.0467, 0.0535)
    ctrl = pair("r6", "r5", 6, -0.0383, 0.0546, 0.0625)

    check("r11 the protocol pair is SIGNED", proto["signed"], True, src)
    check("r11 the protocol pair clears its own MDD80",
          abs(proto["delta"]) >= proto["mdd80"], True, src)
    check("r11 every full-set arm delta is inside its own MDD80",
          all(abs(r["delta"]) < r["mdd80"] for r in (matched, r7)), True, src)
    check("r11 the protocol effect is the only full-set pair that is SIGNED",
          sum(1 for r in (proto, matched, r7) if r["signed"]) == 1, True, src)
    check("r11 the n=6 leads are smaller than their own MDD80 (not resolvable at 80% power)",
          abs(lead["delta"]) < lead["mdd80"] and abs(ctrl["delta"]) < ctrl["mdd80"], True, src)
    check("r11 the achieved full-set MDD80 is no better than the pre-registered 0.0236",
          min(matched["mdd80"], r7["mdd80"]) >= 0.0236,
          True, src)
    advisor = open(os.path.join(HERE, "REPORT_TO_ADVISOR.md"), encoding="utf-8").read()
    summary = open(os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"), encoding="utf-8").read()
    check("r11 advisor report quotes the MDD80 disclosure (0.0113 / 0.0244)",
          "MDD80" in advisor and "0.0113" in advisor and "0.0244" in advisor, True,
          "REPORT_TO_ADVISOR.md")
    check("r11 transferable summary quotes the MDD80 disclosure (0.0113 / 0.0244)",
          "MDD80" in summary and "0.0113" in summary and "0.0244" in summary, True,
          "TRANSFERABLE_SUMMARY.md")

    disc = d["judge_strictness_disclosure"]
    check("r11 co_located share, baseline (%)", disc["baseline_report_cell_zeros"]["co_located_pct"],
          18.1, src)
    check("r11 co_located share, p0_v2_20 (%)",
          disc["p0v2_20_report_cell_zeros"]["co_located_pct"], 19.6, src)
    check("r11 co_located share, r7 (%)", disc["r7_all_zeros"]["co_located_pct"], 29.3, src)
    check("r11 P1-targetable share, baseline (%)",
          disc["baseline_report_cell_zeros"]["p1_targetable_pct"], 3.9, src)
    check("r11 P1-targetable share, p0_v2_20 (%)",
          disc["p0v2_20_report_cell_zeros"]["p1_targetable_pct"], 3.6, src)
    check("r11 P1-targetable share, r7 (%)", disc["r7_all_zeros"]["p1_targetable_pct"], 3.8, src)


def audit_f1() -> None:
    """The last mechanism-matched lever, tested for free and falsified at its own target.

    F1 handed the writer the assertion worklist in batches of 6 and demanded one
    assertion_ledger.md line per item. It was fully exercised (53 worklist calls vs 9,
    a ledger in 6/6 cells) and still moved the offline assertion rate by +0.8 pp.

    The ledger is NOT a compliance record, and the first reading of it was wrong. The
    writer numbers its ledger lines from 1 (restarting inside each batch), never with the
    worklist item ids, so those numbers cannot be matched back to the list at all; and of
    its 268 STATED lines only 70 can be found in the report even as a 50-character prefix
    (34 exactly). The earlier "25.7% self-report accuracy" was an artifact of matching the
    writer's own sequence numbers against worklist items.

    RUNBOOK 83 and 84. Artifacts: results/f1_replay.json, results/f1_why.json.
    """
    print("§18 F1 batched assertion, free replay (f1_replay.json)")
    p = os.path.join(RES, "f1_replay.json")
    d = json.load(open(p, encoding="utf-8"))
    src = "f1_replay.json"
    s = d["summary"]
    check("f1 baseline r7 assertion rate", d["baseline_r7_assertion_rate"], 27.1, src)
    check("f1 control pooled assertion rate", s["r10_pooled_rate"], 25.6, src)
    check("f1 treatment pooled assertion rate", s["r11_pooled_rate"], 26.4, src)
    check("f1 pooled delta (pp)", s["pooled_delta_pp"], 0.8, src)
    check("f1 mean-of-tasks delta (pp)", s["paired_delta_mean_pp"], 0.5, src)
    check("f1 the pooled effect is below the +1.6pp that was worth <0.005",
          s["pooled_delta_pp"] < 1.6, True, src)
    check("f1 treatment cells that produced a ledger", s["r11_cells_with_a_ledger"], 6, src)
    check("f1 control worklist calls", s["worklist_calls_r10_total"], 9, src)
    check("f1 treatment worklist calls", s["worklist_calls_r11_total"], 53, src)
    check("f1 the mechanism was exercised (treatment calls well above control)",
          s["worklist_calls_r11_total"] > 3 * s["worklist_calls_r10_total"], True, src)
    check("f1 listed worklist items (treatment cells)", s["r11_worklist_items_listed"], 754, src)
    check("f1 ledger lines", s["ledger_lines_total"], 274, src)
    check("f1 ledger STATED lines", s["ledger_stated_total"], 268, src)
    check("f1 ledger OMITTED lines", s["ledger_omitted_total"], 6, src)
    check("f1 ledger coverage of listed items (%)", s["ledger_coverage_pct_of_listed"], 36.3, src)
    w = json.load(open(os.path.join(RES, "f1_why.json"), encoding="utf-8"))
    ws = w["summary"]
    src2 = "f1_why.json"
    check("f1 why: ledger STATED lines", ws["ledger_stated_total"], 268, src2)
    check("f1 why: STATED sentences found in the report (exact or 50-char prefix)",
          ws["ledger_sentence_any_in_report_total"], 70, src2)
    check("f1 why: STATED sentences exact in the report",
          ws["ledger_sentence_exact_total"], 34, src2)
    check("f1 why: the ledger cannot be mapped to worklist items "
          "(fewer than 30% of its STATED sentences appear in the report)",
          ws["ledger_sentence_any_in_report_total"] / ws["ledger_stated_total"] < 0.30, True, src2)
    check("f1 why: raw (contaminated) pooled rate, control", ws["raw"]["r10"], 25.6, src2)
    check("f1 why: raw (contaminated) pooled rate, treatment", ws["raw"]["r11"], 26.4, src2)
    check("f1 why: prefix-stripped pooled rate, control", ws["stripped"]["r10"], 84.9, src2)
    check("f1 why: prefix-stripped pooled rate, treatment", ws["stripped"]["r11"], 78.8, src2)
    check("f1 why: with the instrument corrected the treatment is WORSE",
          ws["stripped"]["r11"] < ws["stripped"]["r10"], True, src2)
    deltas = [x["delta_pp"] for x in d["paired"]]
    check("f1 per-task deltas spread below zero", min(deltas), -9.5, src)
    check("f1 per-task deltas spread above zero", max(deltas), 14.8, src)
    advisor = open(os.path.join(HERE, "REPORT_TO_ADVISOR.md"), encoding="utf-8").read()
    summary = open(os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"), encoding="utf-8").read()
    check("f1 advisor quotes the ledger numbering defect (renumbers from 1)",
          "renumbers from 1" in advisor, True, "REPORT_TO_ADVISOR.md")
    check("f1 summary quotes the ledger numbering defect (numbers its lines from 1)",
          "numbers its lines from 1" in summary, True, "TRANSFERABLE_SUMMARY.md")


def audit_assertion_instrument() -> None:
    """The 27.1% assertion-rate headline was an instrument artifact.

    Every worklist line is '<n>. [note_xxxxxx.md] <claim>', and the r8 test took the
    numeric tokens of the WHOLE line, so the note-file id's digits entered the
    requirement (a claim read from note_0aa265.md demanded the report contain '0' and
    '265'). That both inflated the denominator - 6,412 of 21,603 claims carried no real
    number at all - and depressed the rate, because nearly every claim demanded two
    accidental digits. Prefix-stripped on the same 132 r7 reports the rate is 84.1%
    (12,765 of 15,178), not 27.1%, and the "flat in list length" reading does not
    survive either (Pearson -0.176 against +0.105).

    RUNBOOK 84. Artifact: results/assertion_rate_stripped.json.
    """
    print("§19 the assertion-rate instrument correction (assertion_rate_stripped.json)")
    p = os.path.join(RES, "assertion_rate_stripped.json")
    d = json.load(open(p, encoding="utf-8"))
    src = "assertion_rate_stripped.json"
    check("instrument: tasks", d["tasks"], 132, src)
    check("instrument: claims", d["claims_total"], 21603, src)
    check("instrument: claims that were numeric only via the note filename",
          d["claims_dropped_by_stripping"], 6412, src)
    raw, st = d["raw"], d["stripped"]
    check("instrument: raw (contaminated) rate reproduces the old headline", raw["rate"], 27.1, src)
    check("instrument: raw numeric claims", raw["numeric_claims"], 21590, src)
    check("instrument: raw asserted", raw["asserted"], 5861, src)
    check("instrument: raw pearson(claims, rate)", raw["pearson_claims_vs_rate"], 0.105, src)
    check("instrument: raw quintile rates", [q["rate"] for q in raw["by_quintile"]],
          [22.8, 26.0, 29.3, 26.8, 28.8], src)
    check("instrument: prefix-stripped rate (the true one)", st["rate"], 84.1, src)
    check("instrument: stripped numeric claims", st["numeric_claims"], 15178, src)
    check("instrument: stripped asserted", st["asserted"], 12765, src)
    check("instrument: stripped pearson(claims, rate)", st["pearson_claims_vs_rate"], -0.176, src)
    check("instrument: stripped quintile rates", [q["rate"] for q in st["by_quintile"]],
          [85.0, 85.0, 88.9, 83.7, 80.1], src)
    check("instrument: the stripped rate is above 80% (the premise of the r8/r9/F1 closures "
          "was wrong)", st["rate"] > 80.0, True, src)
    check("instrument: the stripped rate is no longer flat across quintiles "
          "(spread above the old 6.5pp)",
          max(q["rate"] for q in st["by_quintile"]) - min(q["rate"] for q in st["by_quintile"])
          > 6.5, True, src)
    advisor = open(os.path.join(HERE, "REPORT_TO_ADVISOR.md"), encoding="utf-8").read()
    summary = open(os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"), encoding="utf-8").read()
    check("instrument: advisor quotes the corrected rate (84.1%)", "84.1%" in advisor, True,
          "REPORT_TO_ADVISOR.md")
    check("instrument: summary quotes the corrected rate (84.1%)", "84.1%" in summary, True,
          "TRANSFERABLE_SUMMARY.md")


def audit_r12_proposition_gap() -> None:
    """P1: the judged zeros are a missing fact, not a missing sentence.

    120 zero-scored cells were hand-labelled (40 per population). value_absent holds
    60.0-80.0%, attribute_mismatch 7.5-27.5%, judge_strict only 5.0-7.5%, and no
    mechanically fixable class reaches the pre-registered 40.0% threshold in any
    population, so P2 was not entered. The same run retracts §81's co_located bucket:
    of the 30 cells r10 calls co_located, none is a co-located proposition.

    RUNBOOK 85. Artifacts: results/r12_proposition_gap.json, results/r12_labels_human.json,
    results/r12_cases.jsonl.
    """
    print("§20 P1 proposition-level gap classification (r12_proposition_gap.json)")
    p = os.path.join(RES, "r12_proposition_gap.json")
    d = json.load(open(p, encoding="utf-8"))
    src = "r12_proposition_gap.json"
    check("p1: cells labelled", d["n"], 120, src)
    check("p1: labels supplied for every cell", d["labels_missing"], [], src)
    check("p1: no stray labels", d["labels_extra"], [], src)
    check("p1: threshold is the pre-registered 40.0%", d["decision"]["threshold_pct"], 40.0, src)
    pops = d["sources"]
    check("p1: baseline n", pops["baseline_report_cell"]["n"], 40, src)
    check("p1: p0v2_20 n", pops["p0v2_20_report_cell"]["n"], 40, src)
    check("p1: r7 n", pops["r7_all_zeros"]["n"], 40, src)
    check("p1: baseline zero population", pops["baseline_report_cell"]["population_n"], 824, src)
    check("p1: p0v2_20 zero population", pops["p0v2_20_report_cell"]["population_n"], 877, src)
    check("p1: r7 zero population", pops["r7_all_zeros"]["population_n"], 5404, src)

    def share(pop: str, label: str) -> float:
        return pops[pop]["labels"][label]["pct"]

    check("p1: baseline value_absent", share("baseline_report_cell", "value_absent"), 72.5, src)
    check("p1: baseline attribute_mismatch",
          share("baseline_report_cell", "attribute_mismatch"), 10.0, src)
    check("p1: p0v2 value_absent", share("p0v2_20_report_cell", "value_absent"), 60.0, src)
    check("p1: p0v2 attribute_mismatch",
          share("p0v2_20_report_cell", "attribute_mismatch"), 27.5, src)
    check("p1: r7 value_absent", share("r7_all_zeros", "value_absent"), 80.0, src)
    check("p1: r7 judge_strict", share("r7_all_zeros", "judge_strict"), 7.5, src)
    check("p1: pooled n", d["pooled"]["n"], 120, src)
    check("p1: pooled value_absent", d["pooled"]["labels"]["value_absent"]["pct"], 70.8, src)
    check("p1: pooled attribute_mismatch",
          d["pooled"]["labels"]["attribute_mismatch"]["pct"], 15.0, src)
    check("p1: pooled judge_strict", d["pooled"]["labels"]["judge_strict"]["pct"], 5.8, src)
    check("p1: fixable total baseline", d["decision"]["per_population"]["baseline_report_cell"]
          ["fixable_total_pct"], 22.5, src)
    check("p1: fixable total p0v2", d["decision"]["per_population"]["p0v2_20_report_cell"]
          ["fixable_total_pct"], 35.0, src)
    check("p1: fixable total r7", d["decision"]["per_population"]["r7_all_zeros"]
          ["fixable_total_pct"], 12.5, src)
    check("p1: pooled fixable total", d["decision"]["pooled_fixable_total_pct"], 23.3, src)
    check("p1: the largest single fixable class is p0v2 attribute_mismatch",
          d["decision"]["per_population"]["p0v2_20_report_cell"]["top_fixable"],
          "attribute_mismatch", src)
    check("p1: no population triggers P2",
          d["decision"]["any_population_triggers_p2"], False, src)

    # the regex labeller may not authorise a spend: its agreement with the hand labels
    check("p1: regex labeler exact agreement with hand labels",
          d["classifier_check"]["exact_agreement"]["n"], 24, src)
    check("p1: regex labeler agreement percent",
          d["classifier_check"]["exact_agreement"]["pct"], 20.0, src)

    # §81's co_located bucket does not survive
    cc = d["r10_cross_check"]
    check("p1: r10 co_located cells in sample", cc["co_located_n"], 30, src)
    check("p1: of them, genuinely co-located propositions",
          cc["co_located_surviving_as_judge_strict"], 0, src)
    check("p1: of them, value_absent", cc["co_located_human_labels"]["value_absent"], 22, src)
    check("p1: co_located survival percent", cc["co_located_survival_pct"], 0.0, src)

    # every hand label must be inside the declared taxonomy
    lab = json.load(open(os.path.join(RES, "r12_labels_human.json"), encoding="utf-8"))
    known = {"value_absent", "attribute_mismatch", "enumeration_partial", "judge_strict",
             "unit_period_mismatch", "subject_entity_mismatch", "split_ingredients",
             "absent", "no_value_to_test"}
    bad = sorted({v for v in lab["labels"].values() if v not in known})
    check("p1: every hand label is in the declared taxonomy", bad, [],
          "r12_labels_human.json")

    # The retraction and the verdict must stay in the three documents: an edit that
    # deletes the correction would otherwise leave the old 18-29% reading standing.
    runbook = open(os.path.join(HERE, "RUNBOOK_rounds.md"), encoding="utf-8").read()
    advisor = open(os.path.join(HERE, "REPORT_TO_ADVISOR.md"), encoding="utf-8").read()
    summary = open(os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"), encoding="utf-8").read()
    check("p1: RUNBOOK still marks the co_located bucket as retracted",
          "RETRACTED by §85" in runbook, True, "RUNBOOK_rounds.md")
    check("p1: advisor report still carries the P2-not-entered verdict",
          "P2 未启动" in advisor, True, "REPORT_TO_ADVISOR.md")
    check("p1: transferable summary still carries the P2-not-entered verdict",
          "so P2 was not entered" in summary, True, "TRANSFERABLE_SUMMARY.md")


def audit_r13_design() -> None:
    """P3.1 pre-registration: judge self-agreement, pinned before run-2 exists.

    The design is written by _analysis/r13_judge_stability.py (see RUNBOOK §86) and
    freezes the sample, protocol, and decision thresholds before any re-judgement is
    launched, so the eventual judge-noise number cannot be reverse-engineered to fit.
    Artifact: results/r13_design.json.
    """
    print("§21 P3.1 judge self-agreement design (r13_design.json)")
    d = json.load(open(os.path.join(RES, "r13_design.json"), encoding="utf-8"))
    src = "r13_design.json"
    check("p3: run1 is the chunk-8 baseline judgement", d["run1"]["label"],
          "baseline_cs8", src)
    check("p3: run2 is the new self re-judgement", d["run2"]["label"],
          "baseline_cs8_self", src)
    check("p3: run2 file name", os.path.basename(d["run2"]["file"]),
          "result_ms_deepresearch_v2_baseline_cs8_self.jsonl", src)
    check("p3: protocol chunk_size", d["run2"]["protocol"]["chunk_size"], 8, src)
    check("p3: protocol max_workers", d["run2"]["protocol"]["max_workers"], 1, src)
    check("p3: judge model", d["run2"]["protocol"]["model"], "gpt-5.6-terra", src)
    check("p3: sample n", d["sample"]["n"], 40, src)
    check("p3: sample seed", d["sample"]["seed"], 20261202, src)
    check("p3: sample has exactly n idx", len(d["sample"]["idx"]), 40, src)
    check("p3: sample first3", d["sample"]["first3"], [2, 3, 5], src)
    check("p3: sample last3", d["sample"]["last3"], [127, 128, 132], src)
    check("p3: protocol-pair sd reference",
          d["decision_rule"]["protocol_sd_reference"], 0.0464, src)
    check("p3: noise floor", d["decision_rule"]["floor"], 0.023, src)
    check("p3: verdict 'indistinguishable' branch present",
          d["decision_rule"]["ge_protocol_sd"].startswith("indistinguishable_from_judge_noise"),
          True, src)
    check("p3: verdict 'judge_quiet' branch present",
          d["decision_rule"]["le_floor"].startswith("judge_quiet"), True, src)
    check("p3: verdict 'disclose_widen' branch present",
          d["decision_rule"]["between"].startswith("disclose_widen"), True, src)
    runbook = open(os.path.join(HERE, "RUNBOOK_rounds.md"), encoding="utf-8").read()
    check("p3: RUNBOOK carries the §86 pre-registration", "§86" in runbook, True,
          "RUNBOOK_rounds.md")
    check("p3: RUNBOOK names the self re-judgement file", "baseline_cs8_self" in runbook,
          True, "RUNBOOK_rounds.md")


def audit_r13_results() -> None:
    """P3.1 results: judge self-agreement, computed after run-2 completed.

    Applies the pre-registered decision rule (r13_design.json) to the paired
    deltas.  idx=2 is excluded: its batch-8 rubric_item text is deterministically
    paraphrased by the model ("Nepal's program type" vs "'Dalit Child Grant'
    program type"), so the strict exact-match validator rejects it in run-2 (both
    the main run and the idempotent resume); the scores themselves are unaffected.
    n = 39 paired.  Artifact: results/r13_judge_stability.json.
    """
    print("§21 P3.1 judge self-agreement results (r13_judge_stability.json)")
    d = json.load(open(os.path.join(RES, "r13_judge_stability.json"), encoding="utf-8"))
    src = "r13_judge_stability.json"
    check("p3r: run1 valid rows", d["run1_n"], 132, src)
    check("p3r: run2 valid rows (idx=2 excluded)", d["run2_n"], 39, src)
    check("p3r: sample n", d["sample_n"], 40, src)
    check("p3r: paired n", d["paired_n"], 39, src)
    check("p3r: mean delta (4dp)", round(d["mean_delta"], 4), 0.003, src)
    check("p3r: judge noise sd (4dp)", round(d["judge_noise_sd"], 4), 0.0457, src)
    check("p3r: exact agreement n", d["exact_agreement_n"], 9, src)
    check("p3r: exact agreement (4dp)", round(d["exact_agreement"], 4), 0.2308, src)
    check("p3r: max abs delta (4dp)", round(d["max_abs_delta"], 4), 0.1695, src)
    check("p3r: verdict", d["verdict"], "disclose_widen", src)

    # §86 downgrade must propagate to the outward documents: §77/§82 may no longer
    # read as an unqualified SIGNED full-set effect.
    summary = open(os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"), encoding="utf-8").read()
    advisor = open(os.path.join(HERE, "REPORT_TO_ADVISOR.md"), encoding="utf-8").read()
    runbook = open(os.path.join(HERE, "RUNBOOK_rounds.md"), encoding="utf-8").read()
    check("p3r: summary downgrades the protocol pair from SIGNED",
          "downgraded from SIGNED" in summary and "0.0457" in summary, True,
          "TRANSFERABLE_SUMMARY.md")
    check("p3r: summary carries the widened protocol CI and MDD80",
          "0.0234" in summary and "0.0159" in summary, True,
          "TRANSFERABLE_SUMMARY.md")
    check("p3r: advisor report downgrades the protocol pair from SIGNED",
          "已从 SIGNED 降级" in advisor and "0.0457" in advisor, True,
          "REPORT_TO_ADVISOR.md")
    check("p3r: advisor report carries the widened protocol CI and MDD80",
          "0.0234" in advisor and "0.0159" in advisor, True,
          "REPORT_TO_ADVISOR.md")
    check("p3r: RUNBOOK §82 table carries the §86 downgrade note",
          "§86 downgrade" in runbook and "0.0234" in runbook, True,
          "RUNBOOK_rounds.md")


def audit_r13_estimators() -> None:
    """P3.1 follow-up (POST-HOC): the published judge-noise sd depends on the estimator.

    `arm_verdicts.macro_for` returns a POOLED per-task rate despite its name, so
    the corrected figure (0.0457, replacing the superseded 9-task 0.0282) applies
    to pooled deltas.  The official per-task-macro estimator is noisier (0.0654)
    and drifts (-0.0104) on identical reports.  The pre-registered instrument is
    NOT modified; this artifact only decomposes the same paired sample.
    Artifact: results/r13_noise_estimators.json.
    """
    print("§21b P3.1 judge-noise estimators, post-hoc (r13_noise_estimators.json)")
    d = json.load(open(os.path.join(RES, "r13_noise_estimators.json"), encoding="utf-8"))
    src = "r13_noise_estimators.json"
    check("p3e: artifact is marked post-hoc", d["post_hoc"], True, src)
    check("p3e: pre-registered instrument left untouched",
          d["pre_registered_instrument"], "r13_judge_stability.py", src)
    check("p3e: sample reproduces the pre-registered design",
          d["sample_matches_design"], True, src)
    check("p3e: paired n", d["paired_n"], 39, src)
    check("p3e: pooled sd (4dp) == the pre-registered judge noise sd",
          round(d["pooled"]["sd"], 4), 0.0457, src)
    check("p3e: pooled mean delta (4dp)", round(d["pooled"]["mean_delta"], 4), 0.003, src)
    check("p3e: pooled sd CI lower (4dp)", round(d["pooled"]["sd_ci95"][0], 4), 0.0373, src)
    check("p3e: pooled sd CI upper (4dp)", round(d["pooled"]["sd_ci95"][1], 4), 0.0589, src)
    check("p3e: official-macro sd (4dp)", round(d["official_macro"]["sd"], 4), 0.0654, src)
    check("p3e: official-macro mean drift (4dp)",
          round(d["official_macro"]["mean_delta"], 4), -0.0104, src)
    check("p3e: official-macro exact agreement n", d["official_macro"]["exact_n"], 4, src)
    for dim, want in (("info_recall", 0.0499), ("analysis", 0.1143),
                      ("presentation", 0.1263)):
        check(f"p3e: {dim} sd (4dp)", round(d["per_dimension"][dim]["sd"], 4), want, src)
    check("p3e: criterion-level flips", d["criterion_flips"]["flips"], 184, src)
    check("p3e: criterion-level criteria", d["criterion_flips"]["total_criteria"], 2741, src)
    check("p3e: criterion flip rate (4dp)", round(d["criterion_flips"]["rate"], 4), 0.0671, src)
    check("p3e: tasks with zero flips", d["task_clustering"]["zero_flip_tasks"], 2, src)
    check("p3e: worst-5 share of flips (4dp)",
          round(d["task_clustering"]["worst5_share"], 4), 0.2935, src)
    check("p3e: worst-10 share of flips (4dp)",
          round(d["task_clustering"]["worst10_share"], 4), 0.5, src)
    check("p3e: overdispersion vs binomial (2dp)",
          round(d["task_clustering"]["overdispersion_binomial"], 2), 2.52, src)
    check("p3e: superseded n=9 figure", d["superseded"]["figure"], 0.0282, src)
    check("p3e: superseded n=9 sd CI upper bound (4dp)",
          round(d["superseded"]["sd_ci95"][1], 4), 0.054, src)

    # Propagation: the corrected estimator must reach all three living documents.
    summary = open(os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"), encoding="utf-8").read()
    playbook = open(os.path.join(HERE, "TRANSFERABLE_PLAYBOOK.md"), encoding="utf-8").read()
    optim = open(os.path.join(HERE, "TRANSFERABLE_OPTIMIZATIONS.md"), encoding="utf-8").read()
    check("p3e: summary quotes both estimator sds and the corrected n=30 resolution",
          "0.0457" in summary and "0.0654" in summary and "30" in summary, True,
          "TRANSFERABLE_SUMMARY.md")
    check("p3e: playbook quotes both estimator sds",
          "0.0457" in playbook and "0.0654" in playbook, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("p3e: playbook's MDD table was re-based off the pooled estimator",
          "pooled sd 0.0457" in playbook and "official-macro sd 0.0654" in playbook, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("p3e: optimizations quotes both estimator sds",
          "0.0457" in optim and "0.0654" in optim, True,
          "TRANSFERABLE_OPTIMIZATIONS.md")
    check("p3e: no document still asserts the superseded sd as current",
          "judge noise sd 0.0282" not in summary and "sd of 0.0282, so a" not in playbook,
          True, "TRANSFERABLE_SUMMARY.md / TRANSFERABLE_PLAYBOOK.md")


def audit_assets_doc() -> None:
    """S2: the non-task-specific asset catalog must not drift from the artifacts.

    `TRANSFERABLE_ASSETS.md` re-states, abstractly, figures derived elsewhere in this
    audit.  This section keeps its prose tied to the same artifacts (values are
    re-derived by the sections above; here we pin that the catalog still quotes
    them, and cross-check the two estimator sds against the JSON directly).
    """
    print("§22 S2 transferable asset catalog (TRANSFERABLE_ASSETS.md)")
    adoc = open(os.path.join(HERE, "TRANSFERABLE_ASSETS.md"), encoding="utf-8").read()
    d = json.load(open(os.path.join(RES, "r13_noise_estimators.json"), encoding="utf-8"))
    src = "TRANSFERABLE_ASSETS.md"
    check("assets: carries the four grade tokens",
          all(t in adoc for t in ("`proven`", "`sized`", "`mechanism`", "`retracted`")),
          True, src)
    check("assets: states the scope is independent of the benchmark",
          "independently of DeepResearch Bench II" in adoc, True, src)
    check("assets: states the lab agent is not in this workspace",
          "not in this workspace" in adoc, True, src)
    check("assets: A1 quotes the MDD80 constant", "2.8016" in adoc, True, src)
    check("assets: A2 quotes the exact-agreement rate", "23.1%" in adoc, True, src)
    check("assets: A3 quotes both estimator sds",
          "0.0457" in adoc and "0.0654" in adoc, True, src)
    check("assets: A3 quotes the official-macro drift", "−0.0104" in adoc, True, src)
    check("assets: A4 quotes the retracted win, its broken reference and the control pair",
          "+0.0616" in adoc and "−0.0829" in adoc and "−0.0383" in adoc, True, src)
    check("assets: A5 quotes both matched-subset gaps",
          "−5.2 pp" in adoc and "−16.0 pp" in adoc, True, src)
    check("assets: A6 quotes the pooling-rule swing", "0.6–0.9 pp" in adoc, True, src)
    check("assets: A7 quotes the instrument correction",
          "27.1%" in adoc and "84.1%" in adoc, True, src)
    check("assets: A8 quotes the bar and the largest fixable class",
          "27.5%" in adoc and "40.0%" in adoc, True, src)
    check("assets: A9 quotes the labeller agreement", "20.0%" in adoc, True, src)
    check("assets: A10 quotes the repeat ceiling and the k=9 MDD",
          "at most ~24%" in adoc and "0.0193" in adoc, True, src)
    check("assets: B1 quotes the provenance split",
          "80.0%" in adoc and "6.2%" in adoc, True, src)
    check("assets: B6 quotes the truncation loss",
          "533" in adoc and "299 of 301" in adoc, True, src)
    check("assets: C2 quotes the prompt-rewrite null", "−0.0054" in adoc, True, src)
    check("assets: C3 quotes the ledger-traceability failure",
          "268" in adoc and "78.8%" in adoc and "84.9%" in adoc, True, src)
    check("assets: C4 quotes the protocol effect and its own sd",
          "−0.0123" in adoc and "0.0464" in adoc, True, src)
    check("assets: quotes the gate command and its success line",
          "audit_summary_claims.py" in adoc
          and "all quoted numbers reproduce exactly" in adoc, True, src)
    # Cross-check the two sds the catalog quotes against the artifact itself.
    check("assets: quoted pooled sd == artifact",
          "0.0457" in adoc and round(d["pooled"]["sd"], 4) == 0.0457, True, src)
    check("assets: quoted official-macro sd == artifact",
          "0.0654" in adoc and round(d["official_macro"]["sd"], 4) == 0.0654, True, src)


def audit_flip_classes() -> None:
    """A11: the post-hoc criterion-class flip screen (r13_flip_classes.json).

    The screen asks whether the 184 criterion-level flips are concentrated in
    identifiable criterion phrasings.  It is POST-HOC and hypothesis-generating
    only -- the classes are regex flags, and the §20 labeller agreed with hand
    labels on only 20.0% of cells.  This section pins the artifact's numbers and
    the surviving caveat in the catalog; it does not upgrade the asset's grade.
    """
    print("§23 A11 criterion-class flip screen, post-hoc (r13_flip_classes.json)")
    d = json.load(open(os.path.join(RES, "r13_flip_classes.json"), encoding="utf-8"))
    src = "r13_flip_classes.json"
    check("flipcls: artifact is marked post-hoc", d["post_hoc"], True, src)
    check("flipcls: artifact is hypothesis-generating only",
          d["hypothesis_generating_only"], True, src)
    check("flipcls: pre-registered instrument left untouched",
          d["pre_registered_instrument"], "r13_judge_stability.py", src)
    check("flipcls: recomputed sample reproduces the pre-registered design",
          d["sample_matches_design"], True, src)
    check("flipcls: design sample n", d["design_sample_n"], 40, src)
    check("flipcls: paired n", d["paired_n"], 39, src)
    check("flipcls: the design idx absent from run 2 (hence 39 paired)",
          d["design_idx_missing_from_run2"], [2], src)
    check("flipcls: no design idx absent from run 1",
          d["design_idx_missing_from_run1"], [], src)
    check("flipcls: n criteria", d["n_criteria"], 2741, src)

    # The judge emits THREE verdicts, so the three flip definitions are not
    # interchangeable and each is pinned separately.
    check("flipcls: any-verdict-change flips", d["flips_any_verdict_change"], 184, src)
    check("flipcls: any-verdict-change rate (4dp)",
          round(d["flip_rate_any_verdict_change"], 4), 0.0671, src)
    check("flipcls: score-moving flips", d["flips_score_moving"], 168, src)
    check("flipcls: score-moving rate (4dp)",
          round(d["flip_rate_score_moving"], 4), 0.0613, src)
    check("flipcls: earned-only 0<->1 flips", d["flips_earned_only_0_1"], 163, src)
    check("flipcls: earned-only rate (4dp)",
          round(d["flip_rate_earned_only_0_1"], 4), 0.0595, src)
    check("flipcls: criteria touching the -1 blocked verdict",
          d["criteria_involving_blocked_verdict"], 24, src)
    check("flipcls: verdict transitions sum to the criteria count",
          sum(d["verdict_transitions"].values()), 2741, src)
    check("flipcls: earned->lost / lost->earned direction",
          (d["flip_direction"]["earned_to_lost_1to0"],
           d["flip_direction"]["lost_to_earned_0to1"]), (77, 86), src)
    check("flipcls: no rows skipped for a missing score",
          d["rows_skipped_missing_score"], 0, src)

    # The less-stable classes the corpus flags (z >= 2) ...
    for name, n, flips, rate, comp, ratio, z in (
        ("structural", 472, 55, 0.1165, 0.0569, 2.05, 4.71),
        ("enumeration", 304, 30, 0.0987, 0.0632, 1.562, 2.33),
        ("entity_name", 23, 5, 0.2174, 0.0659, 3.301, 2.89),
    ):
        c = d["classes"][name]
        check(f"flipcls: {name} n", c["n"], n, src)
        check(f"flipcls: {name} flips", c["flips"], flips, src)
        check(f"flipcls: {name} rate (4dp)", round(c["rate"], 4), rate, src)
        check(f"flipcls: {name} complement rate (4dp)",
              round(c["complement_rate"], 4), comp, src)
        check(f"flipcls: {name} ratio (3dp)", round(c["ratio"], 3), ratio, src)
        check(f"flipcls: {name} z (2dp)", round(c["z"], 2), z, src)
    # ... and the more-stable ones.
    for name, rate, comp, ratio, z in (
        ("numeric", 0.0465, 0.0769, 0.605, -2.96),
        ("temporal", 0.0268, 0.0714, 0.376, -2.74),
    ):
        c = d["classes"][name]
        check(f"flipcls: {name} rate (4dp)", round(c["rate"], 4), rate, src)
        check(f"flipcls: {name} complement rate (4dp)",
              round(c["complement_rate"], 4), comp, src)
        check(f"flipcls: {name} ratio (3dp)", round(c["ratio"], 3), ratio, src)
        check(f"flipcls: {name} z (2dp)", round(c["z"], 2), z, src)

    # The screen's substantive reading: phrasing explains only ~20% of the flips.
    check("flipcls: unstable classes are the z>=2 set",
          d["unstable_classes"], ["entity_name", "enumeration", "structural"], src)
    check("flipcls: explained excess flips (2dp)",
          round(d["explained_excess_flips"], 2), 36.36, src)
    check("flipcls: explained share of all flips (4dp)",
          round(d["explained_share_of_all_flips"], 4), 0.1976, src)
    check("flipcls: structural excess (2dp)",
          round(d["classes"]["structural"]["excess_flips"], 2), 23.32, src)
    check("flipcls: enumeration excess (2dp)",
          round(d["classes"]["enumeration"]["excess_flips"], 2), 9.59, src)
    check("flipcls: entity_name excess (2dp)",
          round(d["classes"]["entity_name"]["excess_flips"], 2), 3.46, src)
    check("flipcls: numeric excess is negative (a stable class)",
          round(d["classes"]["numeric"]["excess_flips"], 2), -18.14, src)

    # The class effect is confined to the recall dimension.
    for dim, n, flips, rate in (("info_recall", 2053, 125, 0.0609),
                                ("analysis", 461, 44, 0.0954),
                                ("presentation", 227, 15, 0.0661)):
        b = d["by_dimension"][dim]
        check(f"flipcls: {dim} n", b["n"], n, src)
        check(f"flipcls: {dim} flips", b["flips"], flips, src)
        check(f"flipcls: {dim} rate (4dp)", round(b["rate"], 4), rate, src)
    sw = d["structural_within_dimension"]
    check("flipcls: info_recall structural vs non-structural rates",
          (sw["info_recall"]["structural"]["rate"],
           sw["info_recall"]["non_structural"]["rate"]), (0.1254, 0.0476), src)
    check("flipcls: presentation structural vs non-structural rates",
          (sw["presentation"]["structural"]["rate"],
           sw["presentation"]["non_structural"]["rate"]), (0.0656, 0.0663), src)

    # Flips were not driven by the judge writing less.
    jr = d["judge_reasoning"]
    check("flipcls: flipped mean run-1 reason length (1dp)",
          round(jr["flipped"]["mean_r1_reason_len"], 1), 101.9, src)
    check("flipcls: stable mean run-1 reason length (1dp)",
          round(jr["stable"]["mean_r1_reason_len"], 1), 84.5, src)
    check("flipcls: flipped empty-evidence share (4dp)",
          round(jr["flipped"]["empty_r1_evidence_share"], 4), 0.5, src)
    check("flipcls: stable empty-evidence share (4dp)",
          round(jr["stable"]["empty_r1_evidence_share"], 4), 0.5714, src)

    # A11 must carry the screening caveat and all three flip definitions; keep the
    # check inside the A11 block so A9's own 20.0% cannot satisfy it.
    adoc = open(os.path.join(HERE, "TRANSFERABLE_ASSETS.md"), encoding="utf-8").read()
    a11 = adoc.split("### A11.", 1)[1].split("## §B", 1)[0] if "### A11." in adoc else ""
    check("flipcls: A11 entry exists in the catalog", "### A11." in adoc, True,
          "TRANSFERABLE_ASSETS.md")
    check("flipcls: A11 carries the 20.0% labeller caveat and post-hoc status",
          "20.0%" in a11 and "hypothesis-generating only" in a11, True,
          "TRANSFERABLE_ASSETS.md")
    check("flipcls: A11 quotes all three flip definitions",
          "0.0671" in a11 and "0.0613" in a11 and "0.0595" in a11, True,
          "TRANSFERABLE_ASSETS.md")
    check("flipcls: A11 quotes the ~20% explained share",
          "0.1976" in a11, True, "TRANSFERABLE_ASSETS.md")
    check("flipcls: A11 grades the asset `mechanism`",
          "`mechanism`" in a11, True, "TRANSFERABLE_ASSETS.md")


def audit_s3_preflight() -> None:
    """§24 The S3/D1 pre-run falsification (s3_preflight.json, s3_design_v2.json).

    The user chose S3: make D1 (the two evidence families the agent holds but
    never delivers) a PRE-REGISTERED experiment on the judge-free ledger metric.
    The design was frozen, then amended (control replay + round budget), and the
    free pre-flight measured how much of the loss the proposed writer-only
    appendix can even mention.  Every cap lands below the pre-registered floor
    of 0.023, so no arm was opened and 0 Tavily credits were spent.  This section
    pins the reach table, the floor/ceiling and the ARM NOT RUN decision; it also
    fails if the A12 entry or RUNBOOK §89 drops the ceiling or the ANY-token
    caveat (R.present is an any-token test, so the figure is an upper bound).
    """
    print("§24 S3/D1 evidence-delivery guarantee: pre-run falsification "
          "(s3_preflight.json)")
    pf = json.load(open(os.path.join(RES, "s3_preflight.json"), encoding="utf-8"))
    d = json.load(open(os.path.join(RES, "s3_design_v2.json"), encoding="utf-8"))
    src = "s3_preflight.json"
    ds = "s3_design_v2.json"

    # -- the corpus the reach was measured on ---------------------------------
    check("s3: pre-flight covered every paired task", pf["tasks"], 132, src)
    check("s3: pre-flight has one per-task row per task", len(pf["per_task"]), 132, src)
    check("s3: candidate rows per task (p50)", pf["candidates"]["p50"], 1503, src)
    check("s3: candidate rows total", pf["candidates"]["sum"], 237285, src)
    check("s3: rows whose numbers are absent from the notes (p50)",
          pf["numeric_absent_from_notes"]["p50"], 431, src)
    check("s3: rows whose numbers are absent from the notes (total)",
          pf["numeric_absent_from_notes"]["sum"], 72608, src)

    # -- the reach table: bodies_only coverage at each appendix cap -----------
    check("s3: cap 36 covers 16 of the 337 bodies_only losses",
          pf["caps"]["36"]["bodies_only"], [16, 337], src)
    check("s3: cap 36 notes_only coverage (shared by both arms, not the lever)",
          pf["caps"]["36"]["notes_only"], [62, 340], src)
    check("s3: cap 48 covers 24 of the 337 bodies_only losses",
          pf["caps"]["48"]["bodies_only"], [24, 337], src)
    check("s3: cap 60 adds nothing over cap 48",
          pf["caps"]["60"]["bodies_only"], pf["caps"]["48"]["bodies_only"], src)
    check("s3: cap 96 covers 37 of the 337 bodies_only losses",
          pf["caps"]["96"]["bodies_only"], [37, 337], src)
    check("s3: unbounded covers 186 of the 337 bodies_only losses",
          pf["caps"]["all"]["bodies_only"], [186, 337], src)
    check("s3: unbounded bodies_only share (4dp)",
          round(pf["caps"]["all"]["bodies_only_share"], 4), 0.5519, src)
    check("s3: unbounded notes_only coverage", pf["caps"]["all"]["notes_only"],
          [269, 340], src)

    # -- the incremental ceilings (only bodies_only is incremental) -----------
    check("s3: cap 36 incremental ceiling of the macro (4dp)",
          round(d["reach"]["36"]["incremental_ceiling"], 4), 0.0017, ds)
    check("s3: cap 48 incremental ceiling (4dp)",
          round(d["reach"]["48"]["incremental_ceiling"], 4), 0.0025, ds)
    check("s3: cap 96 incremental ceiling (4dp)",
          round(d["reach"]["96"]["incremental_ceiling"], 4), 0.0039, ds)
    check("s3: unbounded incremental ceiling (4dp)",
          round(d["reach"]["all"]["incremental_ceiling"], 4), 0.0198, ds)
    check("s3: no cap clears the 0.023 floor",
          d["appendix_cap"]["clearing_caps"], [], ds)
    check("s3: the shipped cap 36 does not clear the floor",
          d["appendix_cap"]["shipped_clears_floor"], False, ds)
    check("s3: shipped appendix cap", d["appendix_cap"]["shipped"], 36, ds)
    check("s3: the best conceivable effect is not better than the noise",
          d["reach"]["all"]["incremental_ceiling"] > d["power"]["mdd80_ledger_paired"],
          True, ds)
    check("s3: pre-flight verdict", d["preflight_verdict"],
          "underpowered_by_construction", ds)

    # -- the pre-registered floor and ceiling are unchanged -------------------
    check("s3: pre-registered floor", d["decision_rule"]["floor"], 0.023, ds)
    check("s3: pre-registered ceiling", d["decision_rule"]["ceiling"], 0.0662, ds)
    check("s3: MDD80 on the paired ledger statistic (4dp)",
          round(d["power"]["mdd80_ledger_paired"], 4), 0.0197, ds)
    check("s3: paired ledger sd the MDD80 is sized on (4dp)",
          round(d["power"]["sd_ledger_paired_measured"], 4), 0.0808, ds)
    check("s3: sample n", d["sample"]["n"], 132, ds)

    # -- the amendment: a replay is differenced against a control replay ------
    check("s3: reference arm is the unpatched control replay",
          d["reference"]["label"], "s3c_control_replay", ds)
    check("s3: reference arm name", d["reference"]["arm"], "ms-agent-s3c", ds)
    check("s3: shipped p0v2_20 demoted to a sanity reference",
          d["sanity_reference"]["label"], "p0v2_20_shipped", ds)
    check("s3: round budget raised in BOTH arms (v1)",
          d["round_budget"]["v1_reporter_only_max_chat_round"], 48, ds)
    check("s3: round budget raised in BOTH arms (v2)",
          d["round_budget"]["v2_reporter_only_max_chat_round"], 72, ds)
    check("s3: the round-budget change applies to treatment and control",
          d["round_budget"]["applies_to"], ["ms-agent-s3", "ms-agent-s3c"], ds)
    check("s3: amendment records the frozen v1 design it amends",
          d["amends"]["sha16"], "bbcad9ab34cc46b7", ds)
    check("s3: frozen instruments unchanged (3/3)",
          d["frozen_instruments"],
          {"_analysis/r13_judge_stability.py": "94b872b16ac93e1f",
           "_analysis/results/r13_design.json": "d1cb62a4d996c62b",
           "_analysis/rubric_loss_ledger.py": "41c811b1dfcbce32"}, ds)
    check("s3: pre-flight artifact hash recorded in the design",
          d["preflight_source"]["sha16"], "91162a6154cc6da7", ds)
    check("s3: the zero set is sc <= 0, never sc == 0",
          "sc <= 0" in d["statistic"]["cell_rule"], True, ds)

    # -- what was NOT spent ---------------------------------------------------
    check("s3: the replay was priced at zero Tavily credits",
          d["pricing"]["replay_0_tavily"]["tavily_credits"], 0, ds)
    check("s3: the refused paid alternative, priced (credits)",
          d["pricing"]["fresh_generation_132"]["estimated_credits"], 18744, ds)
    check("s3: unspent budget when the decision was made",
          d["pricing"]["budget_remaining"], 26107, ds)

    # -- the durable write-ups keep the ceiling and the caveat ----------------
    doc = open(os.path.join(B, "_analysis", "TRANSFERABLE_ASSETS.md"),
               encoding="utf-8").read()
    runbook = open(os.path.join(B, "_analysis", "RUNBOOK_rounds.md"),
                   encoding="utf-8").read()
    a12 = doc.split("### A12.", 1)[1].split("### ", 1)[0] if "### A12." in doc else ""
    check("s3: asset A12 exists", bool(a12), True, "TRANSFERABLE_ASSETS.md")
    check("s3: A12 quotes the unbounded ceiling", "0.0198" in a12, True,
          "TRANSFERABLE_ASSETS.md")
    check("s3: A12 quotes the shipped-cap ceiling", "0.0017" in a12, True,
          "TRANSFERABLE_ASSETS.md")
    check("s3: A12 keeps the ANY-token caveat", "ANY-token" in a12, True,
          "TRANSFERABLE_ASSETS.md")
    check("s3: A12 grades the asset `mechanism`", "`mechanism`" in a12, True,
          "TRANSFERABLE_ASSETS.md")
    check("s3: A12 quotes the floor it fails to clear", "0.023" in a12, True,
          "TRANSFERABLE_ASSETS.md")
    check("s3: RUNBOOK carries the §89 write-up",
          "§89" in runbook and "0.0017" in runbook, True, "RUNBOOK_rounds.md")
    check("s3: RUNBOOK §89 records the arm was not run",
          "No cap clears the 0.023 floor" in runbook, True, "RUNBOOK_rounds.md")


def audit_reach_preflight() -> None:
    """§25 Candidates 2/4/1: note-side null, reach tool built, task-term falsified.

    Pins the three artifacts written in the §90 round.  (a) The note-side
    delivery protocol (candidate 2) re-measured JUDGE-FREE on F1's 12 unjudged
    replay cells: its paired deltas are 0.65 pp against a 4.31 pp MDD80 (lenient)
    and 3.98 pp against 16.23 pp (strict), so the lever is null on the ledger
    instrument while §84's corrected lexical instrument puts it 6.1 pp worse.
    (b) The ledger's own attribution re-derived under a paired-context rule
    (candidate 4): the lenient column is hard-asserted against the frozen ledger
    at runtime, so the strict column is the other end of a bracket and every
    bucket share is a range, not a point -- baseline held-but-undelivered is
    0.0662 (lenient) .. 0.1111 (strict), roughly twice what §89/A12 recorded.
    (c) Candidate 1's reach (task_term_preflight.json), reported under BOTH
    normalisations; even under the strict, larger family the span-in-task reach
    is 0.0205, below the 0.023 floor, so no arm was opened.
    """
    print("§25 Candidates 2/4/1: note-side null, reach tool, task-term falsification "
          "(note_delivery_recheck.json, ledger_strict_probe.json, task_term_preflight.json)")

    def f2(x: float) -> str:
        return f"{x:.2f}"

    def f4(x: float) -> str:
        return f"{x:.4f}"

    # -- candidate 2: the note-side protocol, re-measured judge-free ----------
    nd = json.load(open(os.path.join(RES, "note_delivery_recheck.json"), encoding="utf-8"))
    ns = "note_delivery_recheck.json"
    check("c2: pair is r10 control vs r11 batched-ledger treatment",
          [nd["pair"]["control"], nd["pair"]["treatment"]], ["r10", "r11"], ns)
    check("c2: six F1 replay cells re-measured", len(nd["pair"]["cells"]), 6, ns)
    check("c2: distinctiveness cut at max_df 5", nd["max_df"], 5, ns)
    le, st = nd["summary"]["lenient"], nd["summary"]["strict"]
    for arm in ("r10", "r11"):
        check(f"c2: lenient {arm} held criteria", le["by_arm"][arm]["held"], 278, ns)
    check("c2: lenient control undelivered 8/278", le["by_arm"]["r10"]["undelivered"], 8, ns)
    check("c2: lenient treatment undelivered 9/278", le["by_arm"]["r11"]["undelivered"], 9, ns)
    check("c2: lenient control share 2.88%",
          pct(le["by_arm"]["r10"]["undelivered"], le["by_arm"]["r10"]["held"], 2), 2.88, ns)
    check("c2: lenient treatment share 3.24%",
          pct(le["by_arm"]["r11"]["undelivered"], le["by_arm"]["r11"]["held"], 2), 3.24, ns)
    check("c2: lenient paired delta +0.65 pp", f2(le["delta_pp_mean"]), "0.65", ns)
    check("c2: lenient paired sd 3.76 pp", f2(le["delta_pp_sd"]), "3.76", ns)
    check("c2: lenient n", le["n"], 6, ns)
    check("c2: lenient 1 task worse / 1 better",
          [le["tasks_worse"], le["tasks_better"]], [1, 1], ns)
    check("c2: lenient MDD80 4.31 pp", f2(le["mdd80_pp"]), "4.31", ns)
    check("c2: lenient delta sits inside its own noise",
          abs(le["delta_pp_mean"]) < le["mdd80_pp"], True, ns)
    for arm in ("r10", "r11"):
        check(f"c2: strict {arm} held criteria", st["by_arm"][arm]["held"], 106, ns)
        check(f"c2: strict {arm} undelivered 21/106",
              st["by_arm"][arm]["undelivered"], 21, ns)
    check("c2: strict 19.81% on both arms",
          [pct(st["by_arm"]["r10"]["undelivered"], st["by_arm"]["r10"]["held"], 2),
           pct(st["by_arm"]["r11"]["undelivered"], st["by_arm"]["r11"]["held"], 2)],
          [19.81, 19.81], ns)
    check("c2: strict paired delta mean +3.98 pp", f2(st["delta_pp_mean"]), "3.98", ns)
    check("c2: strict paired sd 14.19 pp", f2(st["delta_pp_sd"]), "14.19", ns)
    check("c2: strict 2 tasks worse / 2 better",
          [st["tasks_worse"], st["tasks_better"]], [2, 2], ns)
    check("c2: strict MDD80 16.23 pp", f2(st["mdd80_pp"]), "16.23", ns)
    check("c2: strict delta sits inside its own noise",
          abs(st["delta_pp_mean"]) < st["mdd80_pp"], True, ns)

    # -- candidate 4: the frozen ledger, and the strict bracket ---------------
    ledb = json.load(open(os.path.join(RES, "rubric_loss_ledger_baseline.json"),
                          encoding="utf-8"))
    ledp = json.load(open(os.path.join(RES, "rubric_loss_ledger_p0v2_20.json"),
                          encoding="utf-8"))
    lb, lp = "rubric_loss_ledger_baseline.json", "rubric_loss_ledger_p0v2_20.json"
    check("c4: baseline scored criteria", ledb["total_scored"], 9415, lb)
    check("c4: baseline notes_only", ledb["tally"]["notes_only"], 341, lb)
    check("c4: baseline bodies_only", ledb["tally"]["bodies_only"], 282, lb)
    check("c4: baseline held-but-undelivered 623/9415 = 6.62%", pct(623, 9415, 2), 6.62, lb)
    check("c4: p0v2_20 scored criteria", ledp["total_scored"], 9415, lp)
    check("c4: p0v2_20 notes_only", ledp["tally"]["notes_only"], 340, lp)
    check("c4: p0v2_20 bodies_only", ledp["tally"]["bodies_only"], 337, lp)
    check("c4: p0v2_20 held-but-undelivered 677/9415 = 7.19%", pct(677, 9415, 2), 7.19, lp)

    pr = json.load(open(os.path.join(RES, "ledger_strict_probe.json"), encoding="utf-8"))
    ps = "ledger_strict_probe.json"
    check("c4: the probe covers both arms", sorted(pr["arms"].keys()),
          ["baseline", "p0v2_20"], ps)
    check("c4: strict paired-context window is 200 chars", pr["pair_window"], 200, ps)
    check("c4: distinctiveness cut at max_df 5", pr["max_df"], 5, ps)
    for lab, exp_rep, exp_no, exp_bo, exp_nw, exp_hb, exp_rep_share, exp_len in (
            ("baseline", 2137, 533, 513, 2310, "0.1111", "0.2270", "0.0662"),
            ("p0v2_20", 2161, 587, 550, 2275, "0.1208", "0.2295", "0.0719")):
        a = pr["arms"][lab]
        sc = a["self_check"]
        check(f"c4: {lab} lenient column reproduces the frozen ledger",
              sc["lenient_tally_matches"], True, ps)
        check(f"c4: {lab} scored count matches the frozen artifact",
              sc["scored_matches"], True, ps)
        check(f"c4: {lab} scored criteria", a["total_scored"], 9415, ps)
        tst = a["tally_strict"]
        check(f"c4: {lab} STRICT report delivered", tst["report"], exp_rep, ps)
        check(f"c4: {lab} STRICT notes_only", tst["notes_only"], exp_no, ps)
        check(f"c4: {lab} STRICT bodies_only", tst["bodies_only"], exp_bo, ps)
        check(f"c4: {lab} STRICT nowhere (pure retrieval)", tst["nowhere"], exp_nw, ps)
        check(f"c4: {lab} LENIENT held-but-undelivered share",
              f4(a["shares_lenient"]["held_but_undelivered"]), exp_len, ps)
        check(f"c4: {lab} STRICT held-but-undelivered share",
              f4(a["shares_strict"]["held_but_undelivered"]), exp_hb, ps)
        check(f"c4: {lab} STRICT report share",
              f4(a["shares_strict"]["report"]), exp_rep_share, ps)
    check("c4: the strict rule finds ~1.7x the loss the lenient rule reports",
          pr["arms"]["baseline"]["shares_strict"]["held_but_undelivered"]
          > 1.5 * pr["arms"]["baseline"]["shares_lenient"]["held_but_undelivered"],
          True, ps)
    dp = pr["paired"]["deliv_strict"]
    check("c4: strict paired delta is null (same writer in both arms)",
          f4(dp["delta_mean"]), "0.0086", ps)
    check("c4: strict paired sd", f4(dp["delta_sd"]), "0.0807", ps)
    check("c4: strict paired n", dp["n"], 132, ps)
    check("c4: strict paired MDD80", f4(dp["mdd80_paired"]), "0.0197", ps)
    check("c4: MDD80 obeys Z80*sd/sqrt(n)",
          abs(dp["mdd80_paired"] - 2.8016 * dp["delta_sd"] / (132 ** 0.5)) < 0.0005,
          True, ps)

    # -- candidate 4: the instruments themselves ------------------------------
    for name in ("reach_common.py", "ledger_strict_probe.py", "reach.py",
                 "task_term_preflight.py"):
        check(f"c4: instrument {name} exists",
              os.path.exists(os.path.join(B, "_analysis", name)), True, "_analysis/")
    rc = open(os.path.join(B, "_analysis", "reach_common.py"), encoding="utf-8").read()
    for lit in ("FLOOR = 0.023", "CEILING = 0.0662", "SCORED = 9415",
                "Z80 = 2.8016", "PAIR_WINDOW = 200"):
        check(f"c4: reach_common pins `{lit}`", lit in rc, True, "reach_common.py")
    rz = open(os.path.join(B, "_analysis", "reach.py"), encoding="utf-8").read()
    check("c4: reach.py declares the four ledger buckets",
          'BUCKETS = ("report", "notes_only", "bodies_only", "nowhere")' in rz,
          True, "reach.py")
    check("c4: reach.py defines the delivery statistic", "def delivery" in rz,
          True, "reach.py")
    check("c4: reach.py reads the strict probe for the bracket",
          "ledger_strict_probe.json" in rz, True, "reach.py")
    zt = open(os.path.join(B, "_analysis", "ledger_strict_probe.py"),
              encoding="utf-8").read()
    check("c4: the probe asserts its lenient column against the frozen ledger",
          "lenient_tally_matches" in zt, True, "ledger_strict_probe.py")

    # -- candidate 1: the task-term reach, under both normalisations ----------
    tp = json.load(open(os.path.join(RES, "task_term_preflight.json"), encoding="utf-8"))
    tf = "task_term_preflight.json"
    check("c1: scored base", tp["total_scored"], 9415, tf)
    check("c1: layer rows", tp["layer_rows"], 3880, tf)
    check("c1: layer distribution (absent/bodies_only/notes_only/report)",
          [tp["layer_distribution"][k]
           for k in ("absent", "bodies_only", "notes_only", "report")],
          [1466, 532, 192, 1690], tf)
    check("c1: family rows testable", tp["testable"], 724, tf)
    check("c1: every family row carried a span", tp["family_rows_without_span"], 0, tf)
    check("c1: every family row's task text was found",
          tp["family_rows_task_missing"], 0, tf)
    check("c1: STRICT span-in-task rate", f4(tp["strict_rate"]), "0.1699", tf)
    check("c1: LOOSE token-in-task rate", f4(tp["loose_rate"]), "0.7044", tf)
    check("c1: family normalisation is the lenient ledger share",
          f4(tp["family_share_of_scored"]), "0.0719", tf)
    check("c1: family normalisation is the strict probe share",
          f4(tp["strict_family_share_of_scored"]), "0.1208", tf)
    check("c1: reach STRICT / lenient-norm", f4(tp["reach_strict"]), "0.0122", tf)
    check("c1: reach STRICT / strict-norm", f4(tp["reach_strict_strictnorm"]), "0.0205", tf)
    check("c1: reach LOOSE / lenient-norm", f4(tp["reach_loose"]), "0.0507", tf)
    check("c1: reach LOOSE / strict-norm", f4(tp["reach_loose_strictnorm"]), "0.0851", tf)
    check("c1: the pre-registered floor", tp["floor"], 0.023, tf)
    check("c1: n=132 paired MDD80", tp["mdd80_paired_132"], 0.0197, tf)
    check("c1: even the strict-norm STRICT reach misses the floor",
          [tp["clears_floor_strict"], tp["clears_floor_strict_strictnorm"]],
          [False, False], tf)
    check("c1: the strict-norm reach misses the floor but WOULD be detectable",
          [tp["reach_strict_strictnorm"] < tp["floor"],
           tp["reach_strict_strictnorm"] > tp["mdd80_paired_132"]],
          [True, True], tf)
    check("c1: the LOOSE rule clears, but only as an upper bound",
          [tp["clears_floor_loose"], tp["clears_floor_loose_strictnorm"]],
          [True, True], tf)
    check("c1: the verdict is a free falsification",
          "FALSIFIED FOR FREE" in tp["verdict"], True, tf)

    # -- the durable write-ups keep the bracket and the null ------------------
    runbook = open(os.path.join(B, "_analysis", "RUNBOOK_rounds.md"),
                   encoding="utf-8").read()
    check("c1: RUNBOOK carries the §90 write-up", "§90" in runbook, True,
          "RUNBOOK_rounds.md")
    check("c1: §90 records candidate 1 was falsified for free",
          "falsified for free" in runbook, True, "RUNBOOK_rounds.md")
    check("c1: §90 records the strict bracket",
          "0.1111" in runbook and "0.1208" in runbook, True, "RUNBOOK_rounds.md")
    check("c1: §90 records the note-side null",
          "+0.65 pp" in runbook and "16.23 pp" in runbook, True, "RUNBOOK_rounds.md")
    check("c1: §90 keeps the ANY-token caveat", "ANY-token" in runbook, True,
          "RUNBOOK_rounds.md")
    check("c1: §90 records the corrected lexical instrument",
          "84.9%" in runbook and "78.8%" in runbook, True, "RUNBOOK_rounds.md")
    check("c1: §90 names the three instruments",
          all(n in runbook for n in ("reach_common.py", "ledger_strict_probe.py",
                                     "reach.py")), True, "RUNBOOK_rounds.md")
    check("c4: RUNBOOK §90 records the instrument-bias lesson",
          "understated the delivery loss" in runbook, True, "RUNBOOK_rounds.md")
    check("c1: §90 names the binding constraint (the floor, not power)",
          "Detectability is not the obstacle here" in runbook, True,
          "RUNBOOK_rounds.md")

    # -- the falsifications are quoted in the three reader-facing documents ----
    docs = {}
    for name in ("REPORT_TO_ADVISOR.md", "TRANSFERABLE_SUMMARY.md",
                 "TRANSFERABLE_ASSETS.md"):
        docs[name] = open(os.path.join(B, "_analysis", name),
                          encoding="utf-8").read()

    adv = docs["REPORT_TO_ADVISOR.md"]
    check("advisor: records a third negative experiment",
          "三个反面实验" in adv, True, "REPORT_TO_ADVISOR.md")
    check("advisor: the third one is the task-term checklist",
          "任务术语清单" in adv and "0.0205" in adv and "18,744" in adv, True,
          "REPORT_TO_ADVISOR.md")
    check("advisor: the loss map carries the instrument bracket",
          "22.7% 与 46.7%" in adv and "24.54%" in adv, True,
          "REPORT_TO_ADVISOR.md")
    check("advisor: records the judge-free note-side recheck",
          "2.88%" in adv and "+0.65 pp" in adv and "16.23 pp" in adv, True,
          "REPORT_TO_ADVISOR.md")
    check("advisor: corrects 0.0662 to a floor",
          "0.0662 是下界" in adv, True, "REPORT_TO_ADVISOR.md")

    summ = docs["TRANSFERABLE_SUMMARY.md"]
    check("summary: records the ANY-token lower-bound rule",
          "lower bound by construction" in summ and "0.1111" in summ, True,
          "TRANSFERABLE_SUMMARY.md")
    check("summary: records reach-vs-what-the-writer-holds",
          "not against what the grader rewards" in summ, True,
          "TRANSFERABLE_SUMMARY.md")
    check("summary: records the note-side judge-free null",
          "judge-free" in summ and "+0.65 pp" in summ, True,
          "TRANSFERABLE_SUMMARY.md")
    check("summary: records the task-term falsification and its price",
          "0.0205" in summ and "18,744-credit" in summ, True,
          "TRANSFERABLE_SUMMARY.md")

    a12 = docs["TRANSFERABLE_ASSETS.md"]
    check("assets: A12 calls 0.0662 a floor",
          "floor, not a ceiling" in a12, True, "TRANSFERABLE_ASSETS.md")
    check("assets: A12 points at the generalised reach tool",
          "reach.py" in a12 and "0.0205" in a12, True,
          "TRANSFERABLE_ASSETS.md")
    check("assets: A12 records both halves of the lever closed",
          "neither half was bought" in a12, True, "TRANSFERABLE_ASSETS.md")

    # -- the same lessons are carried into the playbook and optimizations ------
    pb = open(os.path.join(B, "_analysis", "TRANSFERABLE_PLAYBOOK.md"),
              encoding="utf-8").read()
    op = open(os.path.join(B, "_analysis", "TRANSFERABLE_OPTIMIZATIONS.md"),
              encoding="utf-8").read()
    check("playbook: §0 brackets the instrument's own reading error",
          "0.0662 → 0.1111" in pb and "46.68% → 22.70%" in pb, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("playbook: §2 lists the two pre-flight falsifications",
          "16.99%" in pb and "0.0205" in pb and "18,744 credits" in pb, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("playbook: §2 carries the note-side judge-free null",
          "2.88% → 3.24%" in pb and "84.9% → 78.8%" in pb, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("playbook: 7al carries the strict bracket and the ANY-token caveat",
          "7al." in pb and "ANY-token" in pb and "0.1111" in pb, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("playbook: 7am carries the reach-vs-writer rule and the tool",
          "7am." in pb and "reach.py" in pb and "already receive" in pb, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("playbook: 7an carries the never-judged-cell rule",
          "7an." in pb and "19.81%" in pb and "null-to-negative" in pb, True,
          "TRANSFERABLE_PLAYBOOK.md")
    check("optimizations: §5 table carries both pre-flight falsifications",
          "0.0205" in op and "18,744 credits unspent" in op
          and "84.9% → 78.8%" in op, True, "TRANSFERABLE_OPTIMIZATIONS.md")
    check("optimizations: the bracket lesson is one of the emphasis bullets",
          "Three of these deserve emphasis" in op
          and "makes a loss look half its size" in op, True,
          "TRANSFERABLE_OPTIMIZATIONS.md")
    check("optimizations: 4r/4s/4t carry both lessons",
          "### 4r." in op and "### 4s." in op and "### 4t." in op
          and "0.0662" in op and "0.0205" in op, True,
          "TRANSFERABLE_OPTIMIZATIONS.md")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default=os.path.join(HERE, "TRANSFERABLE_SUMMARY.md"))
    args = ap.parse_args()
    print(f"auditing claims quoted in {args.summary}")
    print(f"bench repo: {BT}\n")
    audit_ledger()
    audit_buckets()
    audit_verdicts()
    audit_transition()
    audit_dimension()
    audit_ledger_shape()
    audit_advisor_report()
    audit_external_gap()
    audit_retraction()
    audit_subset_levels()
    audit_not_stated_taxonomy()
    audit_mention_context()
    audit_protocol()
    audit_r8_offline()
    audit_r9()
    audit_r10()
    audit_r11()
    audit_f1()
    audit_assertion_instrument()
    audit_r12_proposition_gap()
    audit_r13_design()
    audit_r13_results()
    audit_r13_estimators()
    audit_assets_doc()
    audit_flip_classes()
    audit_s3_preflight()
    audit_reach_preflight()
    print(f"\n{CHECKS - len(FAILS)}/{CHECKS} claims reproduced from artifacts")
    if FAILS:
        print("\nMISMATCHES (the document, not the artifact, must be fixed):")
        for f in FAILS:
            print("  -", f)
        return 1
    print("all quoted numbers reproduce exactly")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
