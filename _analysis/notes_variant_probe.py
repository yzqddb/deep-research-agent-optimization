#!/usr/bin/env python3
"""notes_variant_probe.py - falsification test for the "value reached the corpus but never a note"
cell produced by notes_handoff.py.

THE RISK THIS MEASURES.  notes_handoff.py calls a criterion "not in notes" when the exact numeric
token taken from the criterion text does not occur in that task's notes.  A note that recorded the
same quantity with different precision ("36.161609" for "36.16", or "36.2") is then miscounted as a
handoff loss, which would inflate the cell with formatting artefacts instead of real losses.

WHY MATCHING IS BOUNDARY-AWARE.  A first version of this probe matched needles with a plain
substring test and loosened down to the integer part ("17.0" -> "17").  That reported only 77 real
losses out of 578 candidates, but the matches were meaningless: "17" occurs inside any number, so
the probe was measuring the ubiquity of small integers.  Loosening may only ever drop *decimal*
precision, and every needle is wrapped in a numeric boundary test, so "17.0" can match "17.0",
"17.05" or "17", but never "117.05" or "217".

STAGES, loosest last.
    exact              the token as written (also its comma-grouped spelling)
    more_precision     the note carries MORE decimals ("36.16" -> "36.161609")
    fewer_decimals_k   the note rounds/truncates to k decimals, k < len(frac)
    integer_only       the note carries only the integer part -- counted as a LOSS, but reported
                       separately, because "36" for "36.16" no longer identifies the quantity
    absent             no stage matched -> a real retrieval -> notes handoff loss

Usage:
    notes_variant_probe.py <census.json> --runs <runs_dir> [--limit N] [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from typing import Dict, List, Tuple

NUM = re.compile(r"\d+(?:[.,]\d+)?")
TOTAL_CRITERIA = 3880


def group_digits(whole: str) -> str:
    return f"{int(whole):,}" if whole.isdigit() else whole


def _boundary(*alts: str) -> re.Pattern[str]:
    body = "|".join(re.escape(a) for a in alts if a)
    return re.compile(r"(?<![\d.,])(" + body + r")(?![\d])")


def stages_for(tok: str) -> List[Tuple[str, re.Pattern[str]]]:
    t = tok.replace(",", "").strip()
    if not NUM.fullmatch(t):
        return []
    whole, _, frac = t.partition(".")
    out: List[Tuple[str, re.Pattern[str]]] = [("exact", _boundary(t, group_digits(whole) + ("." + frac if frac else "")))]
    if frac:
        out.append(("more_precision", re.compile(r"(?<![\d.,])" + re.escape(t) + r"\d+(?![\d])")))
        dec = Decimal(t)
        for k in range(len(frac) - 1, 0, -1):
            q = Decimal(1).scaleb(-k)
            forms = {str(dec.quantize(q, rounding=ROUND_HALF_UP)),
                     str(dec.quantize(q, rounding=ROUND_DOWN))}
            out.append((f"fewer_decimals_{k}", _boundary(*sorted(forms))))
        out.append(("integer_only", _boundary(whole, group_digits(whole))))
    else:
        out.append(("more_precision", re.compile(r"(?<![\d.,])" + re.escape(t) + r"\.\d+(?![\d])")))
        out.append(("integer_only", _boundary(whole, group_digits(whole))))
    return out


def read_notes(task_dir: str, cap: int = 4_000_000) -> str:
    notes = os.path.join(task_dir, "evidence", "notes")
    if not os.path.isdir(notes):
        return ""
    parts, size = [], 0
    for name in sorted(os.listdir(notes)):
        if not name.endswith(".md"):
            continue
        try:
            with open(os.path.join(notes, name), encoding="utf-8", errors="replace") as fh:
                txt = fh.read()
        except OSError:
            continue
        parts.append(txt)
        size += len(txt)
        if size >= cap:
            break
    return "\n".join(parts)


def probe_claim(claim: str, text: str) -> Tuple[str, str, str]:
    """Return ``(stage, claim_token, matched_text)`` for the strongest match.

    ``matched_text`` is what actually appears in the notes, so the caller can
    decide whether that match carries the claim's value at all.
    """
    toks = [t for t in NUM.findall(claim)]
    best = ("absent", "", "")
    rank = {"exact": 1, "more_precision": 2}
    for tok in toks:
        for stage, rx in stages_for(tok):
            m = rx.search(text)
            if not m:
                continue
            if stage in rank:
                return (stage, tok, m.group(0))
            if stage.startswith("fewer_decimals") and best[0] == "absent":
                best = (stage, tok, m.group(0))
            elif stage == "integer_only" and best[0] == "absent":
                best = ("integer_only", tok, m.group(0))
    return best


def classify(claim: str, text: str) -> str:
    return probe_claim(claim, text)[0]


def is_vacuous(claim_tok: str, matched: str) -> bool:
    """True when the note only keeps a number that cannot stand for the claim.

    Two disqualifying shapes: a 1-2 digit integer (``0.66 -> 0``), and rounding
    that throws away >=2 significant digits (``17.0 -> 17`` keeps 2, fine;
    ``9980 -> 99`` would not be).  Only ``integer_only`` can be vacuous.
    """
    m = matched.replace(",", "").strip()
    if not m.isdigit():
        return False
    if len(m.lstrip("0")) <= 2:
        return True
    ct = claim_tok.replace(",", "")
    return len(ct.replace(".", "").lstrip("0")) - len(m.lstrip("0")) >= 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("census")
    ap.add_argument("--runs", required=True, help="workdir root holding <id>/ dirs")
    ap.add_argument("--limit", type=int, default=0, help="0 = all candidate rows")
    ap.add_argument("--json", dest="json_out")
    args = ap.parse_args()

    with open(args.census, encoding="utf-8") as fh:
        census = json.load(fh)

    counts: Dict[str, int] = {}
    rows_scanned = candidates = 0
    by_dim: Dict[str, Dict[str, int]] = {}
    detail: List[Dict[str, object]] = []
    rows_out: List[Dict[str, object]] = []
    cache: Dict[str, str] = {}

    for task in census.get("per_task") or []:
        tid = str(task.get("id") or "")
        work = os.path.join(args.runs, tid)
        for row in task.get("rows") or []:
            rows_scanned += 1
            bodies = row.get("bodies") or [0, 0]
            notes = row.get("notes") or [0, 0]
            if notes[0] or not bodies[0]:
                continue
            if args.limit and candidates >= args.limit:
                break
            candidates += 1
            if tid not in cache:
                cache[tid] = read_notes(work)
            claim = str(row.get("claim") or "")
            stage, tok, matched = probe_claim(claim, cache[tid])
            counts[stage] = counts.get(stage, 0) + 1
            dim = str(row.get("dim") or "?")
            by_dim.setdefault(dim, {})
            by_dim[dim][stage] = by_dim[dim].get(stage, 0) + 1
            rows_out.append({"idx": row.get("idx"), "id": tid, "dim": dim,
                             "claim": claim, "stage": stage,
                             "claim_token": tok, "matched": matched,
                             "vacuous": bool(stage == "integer_only"
                                             and is_vacuous(tok, matched))})
            if stage in ("exact", "more_precision") and len(detail) < 40:
                detail.append({"idx": row.get("idx"), "id": tid, "claim": claim,
                               "stage": stage, "dim": dim})

    exact = counts.get("exact", 0)
    more = counts.get("more_precision", 0)
    rounded = sum(v for k, v in counts.items() if k.startswith("fewer_decimals"))
    integer_only = counts.get("integer_only", 0)
    absent = counts.get("absent", 0)
    real = absent + integer_only
    nonvac = sum(1 for r in rows_out
                 if r["stage"] == "integer_only" and not r["vacuous"])
    band_mid = absent + nonvac

    print(f"census: {args.census}")
    print(f"rows scanned: {rows_scanned}   candidates (census notes=0 & bodies>0): {candidates}")
    print("a candidate is a REAL handoff loss only if no boundary-aware, precision-aware stage matched")
    print(f"  exact presence in notes        {exact:>5}  ({exact / candidates:.1%})" if candidates else "")
    print(f"  note carries more precision    {more:>5}  ({more / candidates:.1%})" if candidates else "")
    print(f"  note rounds/truncates to fewer {rounded:>5}  ({rounded / candidates:.1%})" if candidates else "")
    print(f"  note keeps only the integer    {integer_only:>5}  ({integer_only / candidates:.1%})  <- counted as a loss" if candidates else "")
    print(f"  nothing matched (absent)       {absent:>5}  ({absent / candidates:.1%})" if candidates else "")
    print(f"  => real handoff losses: {real} of {candidates}"
          + (f"  ({real / candidates:.1%})" if candidates else ""))
    print(f"  upper bound if all real:            {candidates}/{TOTAL_CRITERIA} = +{candidates / TOTAL_CRITERIA:.4f}")
    print(f"  upper bound with artefacts removed: {real}/{TOTAL_CRITERIA} = +{real / TOTAL_CRITERIA:.4f}")
    print(f"  integer_only that can stand for the value: {nonvac:>5}"
          + (f"  ({nonvac / candidates:.1%} of candidates)" if candidates else ""))
    print("  defensible band (criterion = 1/3880 of the macro total):")
    print(f"    lower (absent only)              {absent}/{TOTAL_CRITERIA} = +{absent / TOTAL_CRITERIA:.4f}")
    print(f"    mid   (absent + usable integer)  {band_mid}/{TOTAL_CRITERIA} = +{band_mid / TOTAL_CRITERIA:.4f}")
    print(f"    upper (every candidate)          {candidates}/{TOTAL_CRITERIA} = +{candidates / TOTAL_CRITERIA:.4f}")
    print("  by dim: " + json.dumps(by_dim, ensure_ascii=False))
    if detail:
        print("  examples where the note does record the quantity:")
        for d in detail[:6]:
            print(f"    idx {d['idx']} {d['id']} claim={d['claim']!r} -> {d['stage']}")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump({"census": args.census, "rows_scanned": rows_scanned,
                       "candidates": candidates, "stages": counts,
                       "real": real, "by_dim": by_dim, "detail": detail,
                       "nonvacuous_integer": nonvac,
                       "band": {"lower": absent, "mid": band_mid,
                                "upper": candidates,
                                "total_criteria": TOTAL_CRITERIA},
                       "rows": rows_out}, fh,
                      ensure_ascii=False, indent=1)
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
