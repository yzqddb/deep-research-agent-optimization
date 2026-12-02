#!/usr/bin/env python
"""Candidate-1 (task-term assertion checklist) FREE pre-flight.

Question this answers, with 0 credits and 0 Tavily:

    The writer already *receives* the task text.  Candidate 1 proposes to also
    hand it a deterministic checklist of the TASK's own terms via the existing
    reporter prompt + report_tool assertion-ledger protocol.  A checklist built
    from the task text can only *name* things the task text names.  So the hard
    ceiling of the lever is:

        criteria currently HELD but UNDELIVERED  (the ledger's notes_only +
        bodies_only buckets)  AND  whose defining span the TASK TEXT ITSELF
        mentions.

    If that reach cannot clear the pre-registered floor of 0.023 the arm cannot
    be priced at any n, and we falsify candidate 1 for free -- exactly the way
    s3_appendix_preflight.py falsified the S3 appendix lever.

Two presence rules are reported as a bracket, because the honest answer is a
range and not a point:

  STRICT  the criterion's full recorded span appears in the task text.
  LOOSE   any >=4-char latin token, or any >=2-char CJK run, of the span
          appears in the task text.  This is deliberately generous -- it is an
          UPPER bound on what a task-derived checklist could name.

And the *normalisation* is reported twice, because the family's own size is
itself bracketed.  `rubric_loss_ledger.py`'s `present()` is an ANY-token test,
so its bucket shares are LENIENT; `ledger_strict_probe.py` re-runs the same
attribution under a paired-context rule (all numeric tokens plus two
first-occurrence positions within 200 chars) and finds a LARGER loss.  Reach is
therefore printed under the lenient normalisation (the frozen ledger) and under
the strict one (the probe), and the verdict uses the strict one -- the reading
most generous to the lever.

Neither rule may consult the rubric's *answer*: we only ask whether the task
text mentions the criterion's subject.  The rubric supplies the criteria list,
which is the population under study; that is the same licence the ledger and
every other audit instrument in this repo already uses.

Usage:
    "$B/ms-agent/venv/bin/python" task_term_preflight.py \
        --layer results/criterion_layer_p0v2_20.json \
        --ledger results/rubric_loss_ledger_p0v2_20.json \
        --label p0v2_20 --json results/task_term_preflight.json
"""

import argparse
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
RES = os.path.join(HERE, "results")
BT = os.path.join(B, "DeepResearch Bench II", "DeepResearch-Bench-II")

FLOOR = 0.023          # pre-registered decision floor (reach_common.FLOOR)
MDD80_PAIRED_132 = 0.0197   # s3_design_v2 power block, n=132

_WS = re.compile(r"[\s\u3000]+")
_TOK = re.compile(r"[a-z0-9]{4,}|[\u4e00-\u9fff]{2,}")


def nk(s):
    return unicodedata.normalize("NFKC", s or "").lower()


def compact(s):
    return _WS.sub("", nk(s))


def tokens(s):
    return _TOK.findall(nk(s))


def task_text(rec):
    """The text the writer is handed.  content.task is canonical; prompt and
    description are appended when they are not already substrings of it."""
    parts = []
    txt = rec.get("content")
    if isinstance(txt, dict):
        txt = txt.get("task") or ""
    txt = txt or ""
    parts.append(txt)
    for k in ("prompt", "description"):
        v = rec.get(k) or ""
        if v and compact(v) not in compact(txt):
            parts.append(v)
    return "\n".join(parts)


def load_tasks(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            out[rec["id"]] = task_text(rec)
    return out


def load_strict_family_share(bracket_path, label, total_scored):
    """Family share of scored criteria under the strict paired-context rule.

    Returns None when the probe artifact is absent, so the caller can fall back
    to the lenient normalisation and say so rather than inventing a number."""
    if not os.path.exists(bracket_path):
        return None
    try:
        pr = json.load(open(bracket_path, encoding="utf-8"))
    except Exception:
        return None
    arms = pr.get("arms") or {}
    arm = arms.get(label)
    if arm is None:
        for k, v in arms.items():
            if label in k or label in os.path.basename(v.get("runs", "")):
                arm = v
                break
    if arm is None:
        return None
    t = arm.get("tally_strict")
    if not t:
        return None
    tot = arm.get("total_scored") or total_scored
    return (t.get("notes_only", 0) + t.get("bodies_only", 0)) / tot


def span_hit(span, ttext, tcomp):
    s = nk(span).strip()
    if not s:
        return False
    return s in ttext or compact(s) in tcomp


def token_hit(span, ttext, tcomp):
    toks = tokens(span)
    if not toks:
        return False
    return any(t in ttext or t in tcomp for t in toks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--layer", default=os.path.join(RES, "criterion_layer_p0v2_20.json"))
    ap.add_argument("--ledger", default=os.path.join(RES, "rubric_loss_ledger_p0v2_20.json"))
    ap.add_argument("--bracket", default=os.path.join(RES, "ledger_strict_probe.json"))
    ap.add_argument("--tasks", default=os.path.join(BT, "tasks_and_rubrics.jsonl"))
    ap.add_argument("--label", default="p0v2_20")
    ap.add_argument("--strict-family-share", type=float, default=None,
                    help="override the strict family share instead of reading the probe artifact")
    ap.add_argument("--json", default=os.path.join(RES, "task_term_preflight.json"))
    args = ap.parse_args()

    layer = json.load(open(args.layer, encoding="utf-8"))
    rows = layer["rows"]
    led = json.load(open(args.ledger, encoding="utf-8"))
    tally = led["tally"]
    total_scored = led["total_scored"]
    tasks = load_tasks(args.tasks)

    # ---- consistency: the layer file must be the same population as the ledger
    dist = {}
    for r in rows:
        dist[r.get("layer")] = dist.get(r.get("layer"), 0) + 1
    print(f"== task-term pre-flight  ({args.label})")
    print(f"   layer rows {len(rows)}   ledger total_scored {total_scored}")
    print("   layer distribution: " + ", ".join(f"{k}={v}" for k, v in sorted(dist.items())))
    for k in ("notes_only", "bodies_only", "report"):
        if k in dist and tally.get(k) is not None and dist[k] != tally[k]:
            print(f"   NOTE: layer rows {k}={dist[k]} vs ledger tally {k}={tally[k]}"
                  "  (different instruments/populations -- reported, not asserted)")

    FAMILY = ("notes_only", "bodies_only")
    fam = [r for r in rows if r.get("layer") in FAMILY]
    fam_n = len(fam)
    # the ledger is the authority on the family's scored share
    fam_scored_ledger = tally.get("notes_only", 0) + tally.get("bodies_only", 0)

    no_span = [r for r in fam if not [s for s in (r.get("spans") or []) if s and s.strip()]]
    with_span = [r for r in fam if r not in no_span]

    miss_task = [r for r in with_span if r["task_id"] not in tasks]
    testable = [r for r in with_span if r["task_id"] in tasks]

    strict_hits, loose_hits = [], []
    for r in testable:
        ttext = nk(tasks[r["task_id"]])
        tcomp = compact(tasks[r["task_id"]])
        spans = [s for s in (r.get("spans") or []) if s and s.strip()]
        if any(span_hit(s, ttext, tcomp) for s in spans):
            strict_hits.append(r)
        if any(token_hit(s, ttext, tcomp) for s in spans):
            loose_hits.append(r)

    def pct(n, d):
        return 0.0 if not d else n / d

    print(f"\n   -- the lever's family: held-but-undelivered")
    print(f"      ledger  notes_only {tally.get('notes_only')} + bodies_only "
          f"{tally.get('bodies_only')} = {fam_scored_ledger}/{total_scored} "
          f"= {pct(fam_scored_ledger, total_scored):.4f}   (lenient; the lever's TOP ceiling)")
    print(f"      layer rows in family {fam_n}  (no recorded span {len(no_span)}, "
          f"task text missing {len(miss_task)}, testable {len(testable)})")

    if not testable:
        print("\n   VERDICT: nothing testable -- do not price.")
        return 0

    ts, tl = len(strict_hits), len(loose_hits)
    # Reach in SCORED points: scale the family's share by the hit rate inside the
    # testable family (criterion_layer rows carry one criterion each).  Reported
    # under both normalisations because the family's own size is bracketed: the
    # frozen ledger is lenient (present() is ANY-token), the probe is strict.
    base = pct(fam_scored_ledger, total_scored)
    strict_base = load_strict_family_share(args.bracket, args.label, total_scored)
    if args.strict_family_share is not None:
        strict_base = args.strict_family_share
    norm_note = "paired-context probe"
    if strict_base is None:
        strict_base = base
        norm_note = "probe artifact absent -- fell back to the lenient figure"

    rate_s, rate_l = pct(ts, len(testable)), pct(tl, len(testable))
    reach_strict = base * rate_s
    reach_loose = base * rate_l
    reach_strict_s = strict_base * rate_s
    reach_loose_s = strict_base * rate_l

    print(f"\n   -- reach: can a TASK-derived checklist even NAME the loss?")
    print(f"      STRICT span-in-task {ts}/{len(testable)} = {rate_s:.4f}")
    print(f"      LOOSE  token-in-task {tl}/{len(testable)} = {rate_l:.4f}")
    print(f"      family normalisation: lenient {base:.4f} (frozen ledger) .. "
          f"strict {strict_base:.4f} ({norm_note})")

    print(f"\n   -- threshold arithmetic   (pre-registered floor {FLOOR:.4f})")
    for name, r in (
        ("STRICT / lenient-norm", reach_strict),
        ("STRICT / strict-norm", reach_strict_s),
        ("LOOSE  / lenient-norm", reach_loose),
        ("LOOSE  / strict-norm", reach_loose_s),
        ("FAMILY-CEILING strict", strict_base),
    ):
        v = "CLEARS" if r > FLOOR else "CANNOT CLEAR"
        print(f"      {name:<22} {r:.4f}  {v}")

    # the sibling lever's realised effect, for contrast
    sib = {"lenient_delta": 0.0065, "lenient_mdd80": 0.0431,
           "strict_delta": 0.0398, "strict_mdd80": 0.1623,
           "lexical_control": 0.849, "lexical_treatment": 0.788}
    print(f"\n   -- the SIBLING lever (notes-derived worklist, r11 vs r10, 12 replay cells, judge-free)")
    print(f"      lenient delta {sib['lenient_delta']*100:+.2f} pp vs MDD80 {sib['lenient_mdd80']*100:.2f} pp"
          "  -> null (delta < MDD80)")
    print(f"      lexical share {sib['lexical_control']*100:.1f}% -> {sib['lexical_treatment']*100:.1f}%"
          f" ({(sib['lexical_treatment']-sib['lexical_control'])*100:+.1f} pp)  -> worse")

    # verdict uses the STRICT normalisation: the reading most generous to the lever
    if reach_strict_s <= FLOOR:
        verdict = ("CANDIDATE 1 FALSIFIED FOR FREE: even under the strict (larger) family "
                   f"normalisation the span-in-task reach is {reach_strict_s:.4f}, at or below the "
                   f"{FLOOR:.4f} floor.")
    elif reach_strict <= FLOOR < reach_loose:
        verdict = ("CANDIDATE 1 NOT JUSTIFIED AT n=132: the strict rule is below the floor and the "
                   "loose rule is a span-substring upper bound, not an expected effect.")
    else:
        verdict = ("CANDIDATE 1 SURVIVES THE REACH TEST: price an arm (confirm credits first); note "
                   "the sibling notes-side lever measured null-to-negative, so the incremental half "
                   "is the task-term half only.")
    print(f"\n   VERDICT: {verdict}")
    print(f"   (n=132 paired MDD80 = {MDD80_PAIRED_132:.4f}; reach must exceed both the floor and MDD80 "
          "to be both honest and detectable)")

    ex = [(r.get("task_id"), (r.get("spans") or [""])[0][:70]) for r in loose_hits[:6]]
    if ex:
        print("\n   sample of task-term-reachable held-but-undelivered criteria:")
        for tid, sp in ex:
            print(f"      {tid:<10} {sp}")

    out = {
        "label": args.label,
        "layer_file": os.path.relpath(args.layer, HERE).replace("\\", "/"),
        "ledger_file": os.path.relpath(args.ledger, HERE).replace("\\", "/"),
        "bracket_file": os.path.relpath(args.bracket, HERE).replace("\\", "/"),
        "total_scored": total_scored,
        "family_scored": fam_scored_ledger,
        "family_share_of_scored": round(base, 6),
        "strict_family_share_of_scored": round(strict_base, 6),
        "layer_rows": len(rows),
        "layer_distribution": dist,
        "family_layer_rows": fam_n,
        "family_rows_without_span": len(no_span),
        "family_rows_task_missing": len(miss_task),
        "testable": len(testable),
        "strict_hits": ts,
        "loose_hits": tl,
        "strict_rate": round(rate_s, 6),
        "loose_rate": round(rate_l, 6),
        "reach_strict": round(reach_strict, 6),
        "reach_loose": round(reach_loose, 6),
        "reach_strict_strictnorm": round(reach_strict_s, 6),
        "reach_loose_strictnorm": round(reach_loose_s, 6),
        "reach_family_ceiling": round(strict_base, 6),
        "floor": FLOOR,
        "mdd80_paired_132": MDD80_PAIRED_132,
        "clears_floor_strict": reach_strict > FLOOR,
        "clears_floor_loose": reach_loose > FLOOR,
        "clears_floor_strict_strictnorm": reach_strict_s > FLOOR,
        "clears_floor_loose_strictnorm": reach_loose_s > FLOOR,
        "sibling_lever": sib,
        "verdict": verdict,
    }
    with open(args.json, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"\n   wrote {os.path.relpath(args.json, B)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
