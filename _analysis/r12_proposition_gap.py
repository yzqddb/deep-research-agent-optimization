#!/usr/bin/env python3
"""R12 / P1: PROPOSITION-LEVEL GAP between a zero-scored criterion and the closest carrier
in the report it was graded against.

Why this instrument exists.  Every earlier offline instrument in this project (r8's assertion
rate, r10's zero anatomy, F1's ledger check) tested NUMBERS.  On the actual rubric criteria that
is the wrong unit: of 150 sampled zeros per population, 80.4% carry a QUOTED SPAN - a named
entity, a table row label, a categorical class - and only 16.0% carry a numeric value that is not
a year.  r10 counted years and section numbers (Table 2.1.1) as values, which is how it produced
18-29% "co_located".  This script therefore models each criterion as (SUBJECT, VALUES):

  SUBJECT  the quoted span that locates the claim: a section/table name ("In 'Medical Device
           Design'...") or the entity the claim is about ("the construction cost of 'Spirited
           Bamboo'").  Assigned by a locator cue (in/under/在/表格/部分/根据...) on the text
           before the quote; otherwise the first quote is the subject.
  VALUES   every remaining quoted span (the quoted material after the locator) plus every
           numeric value.  Numbers glued to Latin letters (MS15, T2) are identifiers, not
           values; years (1900-2099) are periods, not values; Table 2.1.1 is an identifier.

A criterion with no VALUES at all ("list key algorithms including Forward and Inverse Model
Integration", "明确指出五个关键战略：电子政务、...") asserts a qualitative proposition that no
lexical instrument can adjudicate; those are reported as `no_value_to_test` and are NOT counted
as either a fix or a failure of the writer.

Pre-registered taxonomy (declared in TAXONOMY_DEFINITION below, before the run):

  judge_strict             the criterion's values and its subject are present together (one
                           carrier holds every value) and the item is still 0: the judge wants a
                           further qualifier/explicitness move, not a different fact.
  subject_entity_mismatch  all values in one carrier, but the subject/entity is not identifiable
                           there: the value is attached to a different entity.
  split_ingredients        every value is somewhere in the report, but no single carrier holds
                           them all (the "join the ingredients" loss).
  enumeration_partial      some but not all of the criterion's values are in the report.
  attribute_mismatch       no value is in the report, but a carrier that IS about the subject
                           states a different quoted/numeric value.
  unit_period_mismatch     no value is in the report, and the closest carrier states the
                           criterion's quantity at a 10^k scale or names a different year.
  value_absent             subject present, no value of any kind stated (P0's dominant bucket).
  absent                   subject not identifiable.
  no_value_to_test         criterion carries no quoted/numeric value (diagnostic).

Two deliberate corrections to r10, both of which the earlier instrument got wrong:
  * years (1900-2099) and multi-dot identifiers (Table 2.1.1) are NOT values, and table rows
    ARE carriers - r10's "co_located" was largely a citation year meeting a bibliography line;
  * the shared value does NOT count as subject agreement - subject overlap is computed with the
    value features removed from BOTH sides, so a long quoted value cannot make a criterion
    "co-located" by itself.

PRE-REGISTERED DECISION RULE (do not edit after looking at the output):
  P2 is entered ONLY IF, in at least one population, one MECHANICALLY FIXABLE class holds
  >= 40.0% of the zeros.  Fixable = {subject_entity_mismatch, split_ingredients,
  enumeration_partial, attribute_mismatch, unit_period_mismatch}; the judge-side and supply-side
  classes (judge_strict, value_absent, absent, no_ingredient) cannot trigger P2.
  Validity check: the decision is read off the machine labels ONLY where the stratified manual
  audit (24 items) agrees with them; if the audit contradicts a class, the audit reading governs
  and the class is not treated as mechanically fixable.

Deterministic, offline, zero API spend and zero Tavily spend.

Run:  "$B/ms-agent/venv/bin/python" _analysis/r12_proposition_gap.py
Out:  _analysis/results/r12_proposition_gap.json
      _analysis/results/r12_audit_sheet.json   (fill into r12_manual_audit.json by hand)
"""

import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

B = "<HOST_WORKSPACE>"
BT = os.path.join(B, "DeepResearch Bench II", "DeepResearch-Bench-II")
RES = os.path.join(B, "_analysis", "results")
LAYER_BASELINE = os.path.join(RES, "criterion_layer_baseline.json")
LAYER_P0 = os.path.join(RES, "criterion_layer_p0v2_20.json")
JUDGE_R7 = os.path.join(BT, "result_ms_deepresearch_v2_r7.jsonl")
QUERIES = os.path.join(B, "_pilot", "drb2_query.jsonl")
REPORTS = {
    "baseline": os.path.join(BT, "report_baseline", "ms_deepresearch_v2_baseline"),
    "p0v2_20": os.path.join(BT, "report_p0_cs8", "ms_deepresearch_v2_p0_v2_20"),
    "r7": os.path.join(BT, "report_r7", "ms_deepresearch_v2_r7"),
}

SEED = 20261201
N_PER_POP = 150

CJK = r"\u4e00-\u9fff"
STOP = set("的了和与是在为有以及或等中上下这那一个不也就都而对其此之从到把被所可能将要会可以对")
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)*")
CITE_RE = re.compile(r"\[\d+(?:\s*[,:]\s*\d+)*\]")
YEAR_RE = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")
QUOTE_RE = re.compile(r"['‘“\"「『]([^'’”\"」』\n]{2,80})['’”\"」』]")
CJK_RUN_RE = re.compile("[%s]{2,}" % CJK)
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z\-]{2,}")
TABLE_RE = re.compile(r"^\s*\|")
HEAD_RE = re.compile(r"^\s{0,3}#{1,6}\s")
SEP_ROW_RE = re.compile(r"^[\s|:\-–—]+$")
BIB_RE = re.compile(r"https?://|doi\.org|\barXiv\b|\bet al\b|\bpp\.\s*\d|\[\d+\]\s*$")
SENT_SPLIT_RE = re.compile(r"[。！？!?；;\n]+")

MISMATCH_CUE = re.compile(
    r"不符|不一致|而不是|而非|错误|有误|不正确|与.{0,8}矛盾|"
    r"incorrect|contradict|differs|different from|instead of|rather than|wrong",
    re.I)
OMISSION_CUE = re.compile(
    r"未提及|未明确|没有明确|未说明|未提供|没有提供|未给出|没有给出|未列出|未包含|没有包含|"
    r"未报告|没有报告|未出现|没有出现|未指出|没有指出|"
    r"does not mention|does not provide|does not state|does not include|does not list|"
    r"not mentioned|no mention|fails to|is missing|missing",
    re.I)

FIXABLE = ["subject_entity_mismatch", "split_ingredients", "enumeration_partial",
           "attribute_mismatch", "unit_period_mismatch"]
NOT_FIXABLE = ["judge_strict", "value_absent", "absent", "no_value_to_test"]

TAXONOMY_DEFINITION = {
    "judge_strict": "all values in one carrier, subject identifiable, still scored 0",
    "subject_entity_mismatch": "all values in one carrier, subject not identifiable - value attached to another entity",
    "split_ingredients": "every value is in the report, but no single carrier holds them all",
    "enumeration_partial": "some but not all of the criterion's values are present",
    "attribute_mismatch": "no value present, but a carrier about the subject states a different quoted/numeric value",
    "unit_period_mismatch": "no value present, closest carrier gives 10^k-scaled quantity or a different year",
    "value_absent": "subject present, no value of any kind stated (P0's dominant bucket)",
    "absent": "subject not identifiable",
    "no_value_to_test": "criterion carries no quoted/numeric value - a qualitative proposition no lexical test can adjudicate",
}


# ---------------------------------------------------------------- primitives

def norm_number(tok: str) -> str:
    return tok.replace(",", "").rstrip(".")


def norm_text(t: str) -> str:
    return re.sub(r"\s+", "", t).lower()


def values(text: str):
    """Numeric VALUE tokens: >=2 digits (or one digit + %/万/亿), no years, no multi-dot ids."""
    t = CITE_RE.sub(" ", text)
    out = []
    for m in NUM_RE.finditer(t):
        raw = m.group(0)
        if raw.count(".") >= 2:
            continue
        n = norm_number(raw)
        digits = n.replace(".", "")
        if len(digits) < 2:
            tail = t[m.end():m.end() + 2]
            if re.match(r"[%％万亿]", tail):
                out.append(n)
            continue
        if re.fullmatch(r"(?:19|20)\d{2}", n):
            continue
        out.append(n)
    return out


def years(text: str):
    return sorted(set(YEAR_RE.findall(CITE_RE.sub(" ", text))))


def quoted_spans(text: str):
    return [m.group(1).strip() for m in QUOTE_RE.finditer(text) if len(m.group(1).strip()) >= 2]


LOC_CUE = re.compile(
    r"(?:in|under|within|inside|section|table|chapter|part|appendix|figure|"
    r"在|表格|表|章节|部分|栏目|根据|针对|依据)[\s'‘“\"「『（(：:]*$", re.I)
VAL_CUE = re.compile(
    r"(?:为|是|标为|标作|称为|称作|定义为|占比|得分|列为|记为|"
    r"\b(?:is|are|was|were|equals?|labeled|labelled|classified|identified|stated|"
    r"marked|scores?|results?)\b|"
    r"\b(?:scores?|results?)\s+of\b|\bmarked\s+as\b|\blabell?ed\s+as\b)"
    r"[\s'‘“\"「『（(：:]*$", re.I)
# a section locator is not an entity: "in the 'Related Work' section", "表格二"
SECTION_RE = re.compile(
    r"(?:部分|章节|第[一二三四五六七八九十]+[节章]|表[一二三四五六七八九十\d]|图\s*\d|栏目|"
    r"section|table|figure|appendix|chapter|summary|overview)", re.I)
# payload that is stated without quotes: "including Forward and Inverse Model Integration"
UNQUOTED_VAL = re.compile(
    r"(?:including|includes|such as|namely|i\.e\.,?|包括|如|例如|含|即)[：:\s]*"
    r"([A-Z][A-Za-z0-9 \-/&'’]{3,60}|[^\s，。；、]{2,30})")


def split_quotes(criterion: str):
    """(subject_quote, subject_kind, [value_quotes]) - what locates the claim, what is the value."""
    items = []
    for mo in QUOTE_RE.finditer(criterion):
        q = mo.group(1).strip()
        if len(q) < 2:
            continue
        pre = criterion[max(0, mo.start() - 24):mo.start()]
        if LOC_CUE.search(pre):
            where = "subject"
        elif VAL_CUE.search(pre):
            where = "value"
        else:
            where = None
        items.append((q, where))
    subj = [q for q, w in items if w == "subject"]
    vals = [q for q, w in items if w == "value"]
    rest = [q for q, w in items if w is None]
    if subj:
        subject = subj[0]
        vals = vals + [q for q in rest if q != subject]
    elif vals:
        subject = None
        vals = vals + rest
    elif rest:
        subject, vals = rest[0], rest[1:]
    else:
        subject = None
    kind = "none"
    if subject and SECTION_RE.search(subject):
        kind = "section"
    elif subject:
        kind = "entity"
    return subject, kind, vals


def numeric_values(text: str):
    """Numeric values, excluding years, identifiers glued to Latin letters (MS15, T2), ranges."""
    t = CITE_RE.sub(" ", text)
    out = []
    for m in NUM_RE.finditer(t):
        raw = m.group(0)
        if raw.count(".") >= 2:
            continue
        before = t[max(0, m.start() - 2):m.start()]
        after = t[m.end():m.end() + 1]
        if re.search(r"[A-Za-z]$", before) or re.search(r"[A-Za-z]", after):
            continue
        if re.search(r"\d\s*[-–—~]$", before) or re.match(r"\s*[-–—~]\s*\d", after):
            continue  # member of a range: "1-10 nm", "350–400 Wh/kg"
        n = norm_number(raw)
        digits = n.replace(".", "")
        if len(digits) < 2:
            tail = t[m.end():m.end() + 2]
            if re.match(r"[%％万亿]", tail):
                out.append(n)
            continue
        if re.fullmatch(r"(?:19|20)\d{2}", n):
            continue
        out.append(n)
    return out


def criterion_parts(criterion: str):
    """(subject_quote, subject_kind, values, subject_features) for one criterion.

    values: [{"span","numeric"}] - quoted material after the locator, unquoted payload after
    'including/包括', plus numeric values.
    subject_features: content features with the subject and every value removed, so a long
    quoted value cannot be counted as subject agreement.
    """
    subject, kind, qvals = split_quotes(criterion)
    vals = [{"span": q, "numeric": False} for q in qvals]
    for m in UNQUOTED_VAL.finditer(criterion):
        cand = m.group(1).strip(" ,.;:，。；：")
        if len(cand) >= 3 and cand != subject and cand not in [v["span"] for v in vals]:
            vals.append({"span": cand, "numeric": False})
    vals += [{"span": n, "numeric": True} for n in numeric_values(criterion)]
    cf = feats(criterion)
    payload = set()
    if subject:
        payload |= feats(subject)
    for v in vals:
        payload |= feats(v["span"])
    return subject, kind, vals, (cf - payload)


def present(norm_carrier: str, span: str, is_numeric: bool = False) -> bool:
    n = norm_text(span)
    if not n:
        return False
    if is_numeric:
        return re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d])", norm_carrier) is not None
    return n in norm_carrier


def feats(text: str):
    """CJK character bigrams (stopword chars dropped) + Latin words >=3 chars."""
    out = set()
    for run in CJK_RUN_RE.findall(text):
        for a, b in zip(run, run[1:]):
            if a not in STOP and b not in STOP:
                out.add(a + b)
    for w in LATIN_RE.findall(text):
        out.add(w.lower())
    return out


def carriers(text: str):
    """Prose sentences AND table rows a criterion can be carried by (bibliography excluded)."""
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or BIB_RE.search(s):
            continue
        if TABLE_RE.match(s):
            if SEP_ROW_RE.match(s):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            body = " | ".join(c for c in cells if c)
            if len(body) >= 8:
                out.append({"text": body, "kind": "table", "norm": norm_text(body)})
            continue
        if HEAD_RE.match(s):
            continue
        for sent in SENT_SPLIT_RE.split(s):
            sent = sent.strip()
            if len(sent) >= 8:
                out.append({"text": sent, "kind": "prose", "norm": norm_text(sent)})
    return out


_rcache = {}


def load_report(arm: str, idx) -> str:
    key = (arm, str(idx))
    if key not in _rcache:
        p = os.path.join(REPORTS[arm], "idx-%s.md" % idx)
        try:
            _rcache[key] = open(p, encoding="utf-8", errors="replace").read()
        except FileNotFoundError:
            _rcache[key] = ""
    return _rcache[key]


# ---------------------------------------------------------------- classification

def scale_related(a: str, b: str) -> bool:
    try:
        x, y = float(a), float(b)
    except ValueError:
        return False
    if x <= 0 or y <= 0:
        return False
    for p in (0.01, 0.1, 10.0, 100.0, 1000.0, 10000.0):
        if abs(x / y - p) / p < 0.02:
            return True
    return False


def classify(criterion: str, report_text: str):
    """Return (label, detail). Lexical, deterministic; not an entailment test."""
    car = carriers(report_text)
    subject, kind, vals, subj_feats = criterion_parts(criterion)
    norm_rep = norm_text(report_text)
    yc = years(criterion)

    def best_subject_overlap():
        bi, bov = -1, 0
        for i, c in enumerate(car):
            ov = len(subj_feats & feats(c["text"]))
            if ov > bov:
                bi, bov = i, ov
        return bi, bov

    if not vals:
        bi, bov = best_subject_overlap()
        on_page = bool(subject and present(norm_rep, subject)) or bov >= 2
        return "no_value_to_test", {
            "subject": subject, "subject_kind": kind, "values": [], "subject_on_page": on_page,
            "overlap": bov, "carrier": _txt(car, bi)[:300], "carrier_kind": _kind(car, bi)}

    hits = [v for v in vals if present(norm_rep, v["span"], v["numeric"])]
    subj_on_page = bool(subject and present(norm_rep, subject)) or \
        best_subject_overlap()[1] >= 2
    full = [i for i, c in enumerate(car)
            if all(present(c["norm"], v["span"], v["numeric"]) for v in vals)]

    def pack(label, idx, extra=None):
        d = {"subject": subject, "subject_kind": kind, "values": [v["span"] for v in vals],
             "n_values": len(vals), "n_present_in_report": len(hits),
             "subject_on_page": subj_on_page,
             "carrier": _txt(car, idx)[:300], "carrier_kind": _kind(car, idx)}
        if extra:
            d.update(extra)
        return label, d

    if len(hits) == len(vals):
        if full:
            def ov_of(i):
                return len(subj_feats & (feats(car[i]["text"]) - set().union(
                    *[feats(v["span"]) for v in vals])))
            bi = max(full, key=ov_of)
            named = bool(subject and kind == "entity" and present(car[bi]["norm"], subject))
            if named:
                return pack("judge_strict", bi, {"overlap": ov_of(bi), "subject_in_carrier": True})
            return pack("subject_entity_mismatch", bi,
                        {"overlap": ov_of(bi), "subject_in_carrier": False})
        bi, bov = best_subject_overlap()
        return pack("split_ingredients", bi, {"overlap": bov})

    if hits:
        bi = max(range(len(car)), key=lambda i: (
            sum(1 for v in vals if present(car[i]["norm"], v["span"], v["numeric"])),
            len(subj_feats & feats(car[i]["text"]))))
        return pack("enumeration_partial", bi,
                    {"n_values_present": len(hits)})

    # nothing of the criterion's payload is in the report
    bi, bov = best_subject_overlap()
    ctxt = _txt(car, bi)
    ty = years(ctxt)
    if yc and ty and not (set(yc) & set(ty)):
        return pack("unit_period_mismatch", bi, {"overlap": bov, "why": "year",
                                                 "years_carrier": ty})
    for a in [v["span"] for v in vals if v["numeric"]]:
        for b in numeric_values(ctxt):
            if scale_related(a, b):
                return pack("unit_period_mismatch", bi, {"overlap": bov, "why": "scale",
                                                         "units": [a, b]})
    # a different NUMBER for the same named entity is a wrong value; other quotes are not
    crit_nums = set(norm_text(v["span"]) for v in vals if v["numeric"])
    other_nums = [x for x in numeric_values(ctxt) if x not in crit_nums]
    named_here = bool(subject and kind == "entity" and present(car[bi]["norm"], subject))
    if named_here and other_nums:
        return pack("attribute_mismatch", bi, {"overlap": bov, "carrier_values": other_nums[:8]})
    if subj_on_page:
        return pack("value_absent", bi, {"overlap": bov})
    return pack("absent", bi, {"overlap": bov})


def _txt(car, i):
    return car[i]["text"] if 0 <= i < len(car) else ""


def _kind(car, i):
    return car[i]["kind"] if 0 <= i < len(car) else None


def reason_class(reason: str) -> str:
    r = reason or ""
    if MISMATCH_CUE.search(r):
        return "mismatch"
    if OMISSION_CUE.search(r):
        return "omission"
    return "unlabelled"


# ---------------------------------------------------------------- populations

def load_populations():
    pops = []

    lay = json.load(open(LAYER_BASELINE, encoding="utf-8"))
    rows = [{"idx": r["idx"], "task_id": r.get("task_id"), "dim": r["dim"],
             "criterion": r["criterion"], "reason": r.get("reason")}
            for r in lay["rows"] if r.get("layer") == "report" and r.get("score") == 0]
    pops.append(("baseline_report_cell", "baseline", rows,
                 "baseline, layer=='report', score==0 (the population behind the loss map)"))

    lay2 = json.load(open(LAYER_P0, encoding="utf-8"))
    rows2 = [{"idx": r["idx"], "task_id": r.get("task_id"), "dim": r["dim"],
              "criterion": r["criterion"], "reason": r.get("reason")}
             for r in lay2["rows"] if r.get("layer") == "report" and r.get("score") == 0]
    pops.append(("p0v2_20_report_cell", "p0v2_20", rows2,
                 "p0_v2_20 (chunk-8 reports), layer=='report', score==0"))

    task_of = {}
    with open(QUERIES, encoding="utf-8") as fh:
        for i, ln in enumerate(fh, 1):
            ln = ln.strip()
            if ln:
                task_of[i] = json.loads(ln)["id"]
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
            for dim, items in (res.get("scores") or {}).items():
                if not isinstance(items, dict):
                    continue
                for crit, val in items.items():
                    if isinstance(val, dict) and val.get("score") == 0:
                        rows7.append({"idx": o.get("idx"),
                                      "task_id": task_of.get(o.get("idx")),
                                      "dim": dim, "criterion": crit,
                                      "reason": val.get("reason")})
    pops.append(("r7_all_zeros", "r7", rows7, "r7 (best full-set arm), score==0, all layers"))
    return pops


def sample_rows(rows, n, seed):
    """Deterministic sample, stable under row-order changes: sort, then seeded shuffle."""
    ordered = sorted(rows, key=lambda r: (str(r["idx"]), r["dim"], r["criterion"]))
    rng = random.Random(seed)
    return ordered if n >= len(ordered) else rng.sample(ordered, n)


def join_manual_audit(sheet):
    """Join the hand-filled labels (results/r12_manual_audit.json) to the emitted sheet."""
    p = os.path.join(RES, "r12_manual_audit.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding="utf-8"))
    lab = {e["audit_id"]: e for e in d.get("labels", [])}
    rows, agree = [], 0
    for s in sheet:
        h = lab.get(s["audit_id"])
        if not h:
            continue
        ok = h["label_human"] == s["label_machine"]
        agree += ok
        rows.append({"audit_id": s["audit_id"], "stratum": s["stratum"],
                     "label_machine": s["label_machine"], "label_human": h["label_human"],
                     "agree": ok, "note": h.get("note", "")})
    n = len(rows)
    return {"filled": n, "agreement_n": agree,
            "agreement_pct": round(100.0 * agree / n, 1) if n else None,
            "auditor": d.get("auditor"), "date": d.get("date"),
            "items": rows}


# ---------------------------------------------------------------- main

CASES_PATH = os.path.join(RES, "r12_cases.jsonl")
HUMAN_LABELS_PATH = os.path.join(RES, "r12_labels_human.json")


def main_human() -> int:
    """Report the P1 gap shares from the hand-labelled case set.

    The regex classifier (classify()) is run on the same 120 items only to record how
    often it disagreed with the hand labels - it does not decide anything here.
    """
    cases = []
    with open(CASES_PATH, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    with open(HUMAN_LABELS_PATH, encoding="utf-8") as fh:
        lab = json.load(fh)
    labels = lab["labels"]
    notes = lab.get("notes", {})
    missing = [c["case_id"] for c in cases if c["case_id"] not in labels]
    if missing:
        raise SystemExit("unlabelled cases: %s" % ", ".join(missing[:10]))
    extra = sorted(set(labels) - {c["case_id"] for c in cases})

    pops = {name: len(rows) for name, _arm, rows, _desc in load_populations()}

    per = defaultdict(Counter)
    per_notes = defaultdict(list)
    pooled = Counter()
    by_dim = defaultdict(Counter)
    agree = Counter()
    machine = Counter()
    confusion = defaultdict(Counter)
    machine_errors = []
    for c in cases:
        human = labels[c["case_id"]]
        try:
            mlabel, _detail = classify(c["criterion"], load_report(c["arm"], c["idx"]))
        except Exception as e:  # pragma: no cover - diagnostic only
            mlabel = "CLASSIFIER_ERROR:%r" % (e,)
        per[c["pop"]][human] += 1
        pooled[human] += 1
        by_dim[c["dim"]][human] += 1
        machine[(c["pop"], mlabel)] += 1
        confusion[human][mlabel] += 1
        agree[human == mlabel] += 1
        if c["case_id"] in notes:
            per_notes[c["pop"]].append({"case_id": c["case_id"], "label": human,
                                        "note": notes[c["case_id"]]})
        if human != mlabel and len(machine_errors) < 6:
            machine_errors.append({"case_id": c["case_id"], "human": human,
                                   "machine": mlabel, "criterion": c["criterion"][:220],
                                   "judge_reason": (c.get("reason") or "")[:180]})

    n = len(cases)
    out = {
        "experiment": "r12_proposition_gap",
        "question": ("when a zero-scored criterion comes close to being written, what exactly is "
                     "missing: the entity, the attribute, the unit/period, part of an enumeration, "
                     "or is the proposition substantively there and the judge strict?"),
        "method": {
            "unit_tested": "one zero-scored (idx, criterion) cell; the reader sees the criterion, "
                           "the judge reason, and the two report sentences that best overlap it",
            "how_sampled": ("40 cells per population (seed %d) drawn from the scored-zero report "
                            "cells; the drawn set is frozen in results/r12_cases.jsonl so every "
                            "label is auditable offline" % SEED),
            "who_labelled": ("one session, hand labels in results/r12_labels_human.json; the regex "
                             "classifier ran on the same 120 items only to log its error rate"),
            "why_not_the_classifier": ("the regex (SUBJECT, VALUES) aligner could not certify the "
                                       "payload it extracted - section names became subjects, "
                                       "single quotes in English broke the span pattern, and "
                                       "coincidental numbers matched - so its labels are triage "
                                       "only and never decide a spend"),
            "why_not_numbers_only": ("the rubric's graded payload is mostly QUOTED strings: on 150 "
                                     "cells per population, 149/150 baseline, 150/150 p0v2 and "
                                     "62/150 r7 carried a quote, while only 17/150, 22/150 and "
                                     "33/150 carried a usable number - so the r8/r10/F1 numeric "
                                     "apparatus covered 11-22% of the rubric"),
            "judge_strict_definition": ("the required proposition is substantively in the report "
                                        "but the rubric's label, heading or exact wording is not; "
                                        "curing it would mean showing the writer the rubric, which "
                                        "is forbidden, so it is NOT counted as mechanically fixable"),
            "value_absent_definition": ("the report discusses the topic, often the entity, but the "
                                        "rubric's specific fact/label/number is not stated; this "
                                        "is the retrieval-coverage question r8 and F1 already "
                                        "tested, not a wording question"),
            "not_entailment": "reading 120 cells cannot certify the judge; it classifies what the "
                              "zero is about",
        },
        "taxonomy": TAXONOMY_DEFINITION,
        "fixable_classes": FIXABLE,
        "not_fixable_classes": NOT_FIXABLE,
        "pre_registered_decision_rule": {
            "rule": ("P2 (one variable, free replay, writer blind to the rubric) is entered only if "
                     "one mechanically fixable class holds >=40.0% of the zeros in at least one "
                     "population; judge_strict / value_absent / absent / no_value_to_test cannot "
                     "trigger P2"),
            "threshold_pct": 40.0,
            "declared": "2026-12-01, before the 120 cases were labelled",
        },
        "n": n,
        "labelled": len(labels),
        "labels_missing": missing,
        "labels_extra": extra,
        "population_sizes": pops,
        "sources": {},
        "pooled": {"n": n, "labels": {k: {"n": v, "pct": round(100.0 * v / n, 1)}
                                      for k, v in pooled.most_common()}},
        "by_dim": {d: dict(c.most_common()) for d, c in by_dim.items()},
        "classifier_check": {
            "note": ("the regex classifier of this same script, run on the same 120 items; the "
                     "disagreement column is why the hand labels decide"),
            "exact_agreement": {"n": agree[True], "pct": round(100.0 * agree[True] / n, 1)},
            "human_to_machine": {h: dict(c.most_common()) for h, c in confusion.items()},
            "examples": machine_errors,
        },
    }

    # does r10's co_located bucket survive as a genuinely co-located proposition?
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "r10", os.path.join(B, "_analysis", "r10_zero_anatomy.py"))
        r10 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(r10)
        r10_buckets = Counter()
        co_pairs = Counter()
        for c in cases:
            b10, _d10 = r10.classify(c["criterion"], r10.load_report(c["arm"], c["idx"]))
            r10_buckets[b10] += 1
            if b10 == "co_located":
                co_pairs[labels[c["case_id"]]] += 1
        co_n = r10_buckets.get("co_located", 0)
        js = co_pairs.get("judge_strict", 0)
        out["r10_cross_check"] = {
            "note": ("r10's co_located bucket re-graded against the hand labels on the same 120 "
                     "cells: how many of its 'proposition is there' cases are actually there"),
            "r10_buckets_in_sample": dict(r10_buckets.most_common()),
            "co_located_n": co_n,
            "co_located_human_labels": dict(co_pairs.most_common()),
            "co_located_surviving_as_judge_strict": js,
            "co_located_survival_pct": round(100.0 * js / co_n, 1) if co_n else 0.0,
        }
    except Exception as e:  # pragma: no cover - diagnostic only
        out["r10_cross_check"] = {"error": repr(e)}

    for name, c in per.items():
        out["sources"][name] = {
            "population_n": pops.get(name),
            "n": sum(c.values()),
            "labels": {k: {"n": v, "pct": round(100.0 * v / sum(c.values()), 1)}
                       for k, v in c.most_common()},
            "evidence": per_notes.get(name, []),
        }

    dec = {}
    for name, s in out["sources"].items():
        shares = {k: s["labels"].get(k, {}).get("pct", 0.0) for k in FIXABLE}
        top = max(shares, key=shares.get)
        fixable_total = round(sum(shares.values()), 1)
        dec[name] = {"fixable_shares": shares, "fixable_total_pct": fixable_total,
                     "top_fixable": top, "top_fixable_pct": shares[top],
                     "triggers_p2": shares[top] >= 40.0}
    pooled_shares = {k: out["pooled"]["labels"].get(k, {}).get("pct", 0.0) for k in FIXABLE}
    out["decision"] = {
        "threshold_pct": 40.0,
        "per_population": dec,
        "pooled_fixable_shares": pooled_shares,
        "pooled_fixable_total_pct": round(sum(pooled_shares.values()), 1),
        "pooled_top_fixable": max(pooled_shares, key=pooled_shares.get),
        "any_population_triggers_p2": any(v["triggers_p2"] for v in dec.values()),
        "verdict": ("P2 not entered: no mechanically fixable class reaches 40.0% in any "
                    "population" if not any(v["triggers_p2"] for v in dec.values()) else
                    "P2 entered by the pre-registered rule"),
    }

    p = os.path.join(RES, "r12_proposition_gap.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print("wrote %s" % p)
    print("labelled %d / %d cases (extra %d)" % (len(labels), n, len(extra)))
    for name in out["sources"]:
        s = out["sources"][name]
        print("\n== %s  (n=%d of %d)" % (name, s["n"], s["population_n"] or 0))
        for k, v in s["labels"].items():
            print("   %-24s %3d  %5.1f%%" % (k, v["n"], v["pct"]))
        print("   fixable total: %.1f%%" % dec[name]["fixable_total_pct"])
    print("\n== pooled (n=%d)" % n)
    for k, v in out["pooled"]["labels"].items():
        print("   %-24s %3d  %5.1f%%" % (k, v["n"], v["pct"]))
    print("\nclassifier exact agreement: %s" % out["classifier_check"]["exact_agreement"])
    print("decision: %s" % out["decision"]["verdict"])
    print("any population triggers P2: %s" % out["decision"]["any_population_triggers_p2"])
    return 0


def main() -> int:
    seed, n_per = SEED, N_PER_POP
    for a in sys.argv[1:]:
        if a.startswith("--seed="):
            seed = int(a.split("=", 1)[1])
        elif a.startswith("--n="):
            n_per = int(a.split("=", 1)[1])

    pops = load_populations()
    out = {
        "experiment": "r12_proposition_gap",
        "question": ("when a zero-scored criterion's proposition comes close to being written, "
                     "which ingredient is wrong: the entity, the attribute, the unit/period, part "
                     "of an enumeration, or is the proposition already co-located and the judge "
                     "strict?"),
        "method": {
            "unit_tested": "the criterion's (SUBJECT, VALUES) pair - the quoted entity named by a "
                           "locator ('the share of X', 'in Table Y', 'in 表格') and the quoted or "
                           "numeric values predicated of it; NOT numbers alone",
            "why_not_ingredients": "counting all quotes as one flat ingredient list conflated the "
                                   "subject quote with the value quote, so 'the entity is named but "
                                   "the number is missing' was mislabelled 'enumeration partial'",
            "excluded": "years 1900-2099, multi-dot identifiers (Table 2.1.1), numbers adjacent to "
                        "Latin letters (MS15, T2), bracketed citations",
            "carriers": "prose sentences (split on 。！？!?；;) AND markdown table rows; "
                        "bibliography lines (http/doi/arXiv/et al/pp. N) and headings excluded",
            "subject_identifiable": "the subject quote appears in the report, or report-wide subject "
                                    "features overlap >=2 with the criterion's non-payload features",
            "not_entailment": "lexical only - it can locate the parts, never prove that the judge "
                              "ought to have accepted them",
            "corrects": "r10 counted years and section numbers as values, excluded table rows from "
                        "carriers, and let a shared number count as subject agreement",
        },
        "pre_registered_decision_rule": {
            "fixable_classes": FIXABLE,
            "threshold_pct": 40.0,
            "rule": ("P2 is entered only if one mechanically fixable class holds >=40.0% of the "
                     "zeros in at least one population; judge_strict / value_absent / absent / "
                     "no_value_to_test cannot trigger P2"),
            "validity_check": ("the decision is read off the machine labels only where the 24-item "
                               "manual audit agrees; if the audit contradicts a class, the audit "
                               "reading governs"),
            "declared": "2026-12-01, before this script was run on the samples",
        },
        "taxonomy": TAXONOMY_DEFINITION,
        "sampling": {"seed": seed, "n_per_population": n_per},
        "coverage": {},
        "sources": {},
        "pooled": {},
        "readings": [],
    }

    # how much of the rubric is even testable? (the r8/r10/F1 unit-of-analysis question)
    cov = Counter()
    cov_n = 0
    for _name, _arm, rows, _desc in pops:
        for r in sample_rows(rows, n_per, seed):
            cov_n += 1
            subj, _kind, vals, _sf = criterion_parts(r["criterion"])
            cov["quoted"] += bool(quoted_spans(r["criterion"]))
            cov["numeric_value"] += any(v["numeric"] for v in vals)
            cov["numeric_any"] += bool(values(r["criterion"]))
            cov["year"] += bool(years(r["criterion"]))
            cov["has_subject"] += bool(subj)
            cov["has_values"] += bool(vals)
            cov["no_value_to_test"] += (not vals)
    out["coverage"] = {"n": cov_n, **{k: {"n": v, "pct": round(100.0 * v / cov_n, 1)}
                                     for k, v in cov.items()}}

    pooled = Counter()
    pooled_n = 0
    drawn_all = []

    for name, arm, rows, desc in pops:
        drawn = sample_rows(rows, n_per, seed)
        labels = Counter()
        by_dim = defaultdict(Counter)
        examples = defaultdict(list)
        reason_tab = Counter()
        for r in drawn:
            text = load_report(arm, r["idx"])
            label, detail = classify(r["criterion"], text)
            drawn_all.append({"pop": name, "arm": arm, "row": r, "label": label})
            labels[label] += 1
            by_dim[r["dim"]][label] += 1
            reason_tab[(reason_class(r.get("reason")), label)] += 1
            if len(examples[label]) < 2:
                examples[label].append({
                    "idx": r["idx"], "task_id": r.get("task_id"), "dim": r["dim"],
                    "criterion": r["criterion"][:400],
                    "judge_reason": (r.get("reason") or "")[:300], **detail})
            pooled[label] += 1
            pooled_n += 1

        n = len(drawn)
        out["sources"][name] = {
            "description": desc,
            "population_n": len(rows),
            "n": n,
            "labels": {k: {"n": v, "pct": round(100.0 * v / n, 1) if n else 0.0}
                       for k, v in labels.most_common()},
            "by_dim": {d: dict(c.most_common()) for d, c in by_dim.items()},
            "examples": dict(examples),
            "reason_vs_label": {"%s|%s" % k: v for k, v in reason_tab.most_common()},
        }

    out["pooled"] = {
        "n": pooled_n,
        "labels": {k: {"n": v, "pct": round(100.0 * v / pooled_n, 1) if pooled_n else 0.0}
                   for k, v in pooled.most_common()},
    }

    # r10 cross-tab: re-grade the same drawn items with r10's classifier
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "r10", os.path.join(B, "_analysis", "r10_zero_anatomy.py"))
        r10 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(r10)
        pairs, r10_buckets = Counter(), Counter()
        for it in drawn_all:
            b10, _d10 = r10.classify(it["row"]["criterion"],
                                     r10.load_report(it["arm"], it["row"]["idx"]))
            pairs[(b10, it["label"])] += 1
            r10_buckets[b10] += 1
        co = r10_buckets.get("co_located", 0)
        surv = sum(v for (b10, lab), v in pairs.items()
                   if b10 == "co_located" and lab == "judge_strict")
        out["r10_cross_tab"] = {
            "note": ("r10's bucket -> r12 label on the same drawn items; shows which r10 "
                     "'co_located' zeros were only year/section-number coincidences"),
            "r10_buckets_in_sample": dict(r10_buckets.most_common()),
            "pairs": {"%s -> %s" % k: v for k, v in pairs.most_common()},
            "r10_co_located_total_in_sample": co,
            "co_located_surviving_as_judge_strict": surv,
            "r10_co_located_survival_pct": round(100.0 * surv / co, 1) if co else None,
        }
    except Exception as e:  # pragma: no cover - diagnostic only
        out["r10_cross_tab"] = {"error": repr(e)}

    # manual audit sheet: 8 judge_strict + 8 value_absent + 8 fixable
    rng = random.Random(seed + 1)
    strata = {"judge_strict": 8, "value_absent": 8, "fixable": 8}
    fixable_pool = [it for it in drawn_all if it["label"] in FIXABLE]
    sheet = []
    for sname, k in strata.items():
        pool = (fixable_pool if sname == "fixable"
                else [it for it in drawn_all if it["label"] == sname])
        for it in rng.sample(pool, min(k, len(pool))):
            text = load_report(it["arm"], it["row"]["idx"])
            _lab, det = classify(it["row"]["criterion"], text)
            sheet.append({
                "audit_id": "%s-%02d" % (sname, len(sheet) + 1),
                "stratum": sname,
                "pop": it["pop"],
                "idx": it["row"]["idx"],
                "dim": it["row"]["dim"],
                "criterion": it["row"]["criterion"],
                "judge_reason": (it["row"].get("reason") or "")[:600],
                "carrier_kind": det.get("carrier_kind"),
                "carrier": det.get("carrier"),
                "label_machine": it["label"],
            })
    out["manual_audit"] = {
        "method": ("stratified sample of 8 judge_strict + 8 value_absent + 8 fixable items; the "
                   "auditor reads criterion, closest carrier and judge reason and assigns one "
                   "taxonomy label blind to the machine label, in results/r12_manual_audit.json"),
        "sheet": "results/r12_audit_sheet.json",
        "n": len(sheet),
    }
    joined = join_manual_audit(sheet)
    if joined:
        out["manual_audit"].update(joined)

    # pre-registered decision, applied mechanically
    dec = {}
    for name, s in out["sources"].items():
        shares = {k: s["labels"].get(k, {}).get("pct", 0.0) for k in FIXABLE}
        top = max(shares, key=shares.get)
        dec[name] = {"fixable_shares": shares, "top_fixable": top,
                     "top_fixable_pct": shares[top],
                     "triggers_p2": shares[top] >= 40.0}
    pooled_shares = {k: out["pooled"]["labels"].get(k, {}).get("pct", 0.0) for k in FIXABLE}
    out["decision"] = {
        "per_population": dec,
        "pooled_fixable_shares": pooled_shares,
        "pooled_top_fixable": max(pooled_shares, key=pooled_shares.get),
        "any_population_triggers_p2": any(v["triggers_p2"] for v in dec.values()),
        "threshold_pct": 40.0,
    }

    for name, s in out["sources"].items():
        out["readings"].append(
            "%s (n=%d): %s" % (name, s["n"],
                               ", ".join("%s %s%%" % (k, v["pct"])
                                         for k, v in s["labels"].items())))
    out["readings"].append("P2 triggered by the pre-registered rule: %s"
                          % out["decision"]["any_population_triggers_p2"])

    sp = os.path.join(RES, "r12_audit_sheet.json")
    with open(sp, "w", encoding="utf-8") as fh:
        json.dump({"note": ("audit sheet for r12_proposition_gap.py - fill labels into "
                            "r12_manual_audit.json (audit_id + label_human), do not edit here"),
                   "items": sheet}, fh, ensure_ascii=False, indent=1)

    p = os.path.join(RES, "r12_proposition_gap.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("wrote %s" % p)

    print("coverage: %s" % out["coverage"])
    for name in out["sources"]:
        s = out["sources"][name]
        print("\n== %s  (n=%d of %d)" % (name, s["n"], s["population_n"]))
        for k, v in s["labels"].items():
            print("   %-26s %4d  %5.1f%%" % (k, v["n"], v["pct"]))
    print("\n== pooled (n=%d)" % pooled_n)
    for k, v in out["pooled"]["labels"].items():
        print("   %-26s %4d  %5.1f%%" % (k, v["n"], v["pct"]))
    print("\nr10 cross-tab:", json.dumps(out["r10_cross_tab"], ensure_ascii=False)[:600])
    print("decision:", json.dumps(out["decision"], ensure_ascii=False)[:600])
    return 0


if __name__ == "__main__":
    if "--human-labels" in sys.argv[1:]:
        raise SystemExit(main_human())
    raise SystemExit(main())
