"""Honest attribution: anchored token matching (no substring coincidences)
+ require co-occurrence of the item's two most distinctive tokens in the report.
"""
import os, re, json, glob, collections

B = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"
R = r"<HOST_WORKSPACE>\ms-agent\ms-agent\eval\dr_bench\results"
RUNS = {
    "baseline": (os.path.join(B, "result_ms_deepresearch_v2_baseline.jsonl"),
                 os.path.join(R, "runs_baseline", "ms_deepresearch_v2_baseline")),
    "p0":       (os.path.join(B, "result_ms_deepresearch_v2_p0_v2_20.jsonl"),
                 os.path.join(R, "runs_p0_v2_20", "ms_deepresearch_v2_p0_v2")),
}
idx2id = {}
for line in open(os.path.join(B, "tasks_and_rubrics.jsonl"), encoding="utf-8"):
    line = line.strip()
    if line:
        o = json.loads(line); idx2id[o["idx"]] = o["id"]
def load_scores(p):
    d = {}
    for line in open(p, encoding="utf-8"):
        line = line.strip()
        if line:
            o = json.loads(line); d[o["idx"]] = o["result"]["scores"]
    return d
SC = {k: load_scores(v[0]) for k, v in RUNS.items()}

PCT  = re.compile(r"(?<![\d.,])(\d[\d,]*(?:\.\d+)?)\s?%(?![\d])")
ACRO = re.compile(r"\b([A-Z]{3,}(?:[-/][A-Z0-9]+)*)\b")
NAME = re.compile(r"\b([A-Z][a-z]{2,}(?:\s+(?:of|the|and|for|in)?\s*[A-Z][a-z]{2,})+)\b")
DNUM = re.compile(r"(?<![\d.,])(\d[\d,]*\.\d+)(?![\d])")
NUM  = re.compile(r"(?<![\d.,])(\d[\d,]{1,})(?![\d.,])")

STOP = {"The", "This", "Correctly", "Explicitly", "State", "List", "Point", "Explain", "Compare",
        "Summarize", "Identify", "Analyze", "Analyse", "Describe", "Clearly", "Table", "Tables",
        "Part", "Section", "Report", "Also", "Both", "Note", "Provide", "Discuss", "Include"}

def tokens(text):
    """distinctive tokens of a rubric item, in descending order"""
    out, seen = [], set()
    def add(kind, tok):
        tok = re.sub(r"\s+", " ", tok).strip()
        if kind == "name" and (tok.split()[0] in STOP or len(tok) < 8): return
        if (kind, tok) not in seen:
            seen.add((kind, tok)); out.append((kind, tok))
    for m in PCT.findall(text):  add("pct", m + "%")
    for m in ACRO.findall(text): add("acro", m)
    if not re.search(r"[\u4e00-\u9fff]", text):
        for m in NAME.findall(text): add("name", m)
    for m in DNUM.findall(text): add("dnum", m)
    for m in NUM.findall(text):  add("num", m)
    order = {"pct": 0, "acro": 1, "dnum": 2, "name": 3, "num": 4}
    out.sort(key=lambda kt: order[kt[0]])
    return out

def anchored(hay, kind, tok):
    if kind in ("pct", "dnum", "num"):
        body = re.escape(tok[:-1]) if tok.endswith("%") else re.escape(tok)
        pat = r"(?<![\d.,])" + body + (r"\s?%" if tok.endswith("%") else r"(?![\d.,])") + r"(?![\d])"
        return re.search(pat, hay) is not None
    return re.search(r"\b" + re.escape(tok) + r"\b", hay) is not None

def read_workdir(wd):
    n = [open(f, encoding="utf-8", errors="ignore").read()
         for f in glob.glob(os.path.join(wd, "evidence", "notes", "*.md")) +
                  glob.glob(os.path.join(wd, "evidence", "analyses", "*.md")) +
                  glob.glob(os.path.join(wd, "evidence", "conclusions", "*.md"))]
    ix = os.path.join(wd, "evidence", "index.json")
    if os.path.exists(ix): n.append(open(ix, encoding="utf-8", errors="ignore").read())
    r = [open(f, encoding="utf-8", errors="ignore").read()
         for f in (os.path.join(wd, "final_report.md"), os.path.join(wd, "reports", "report.md"))
         if os.path.exists(f)]
    return "\n".join(n), "\n".join(r)

for label, (_, root) in RUNS.items():
    fk = collections.defaultdict(collections.Counter)
    fd = collections.defaultdict(collections.Counter)
    good = []
    for idx in sorted(idx2id):
        wd = os.path.join(root, idx2id[idx])
        if not os.path.isdir(wd): continue
        base, p0s = SC["baseline"].get(idx, {}), SC["p0"].get(idx, {})
        missed = []
        for dim in ("info_recall", "analysis"):
            for item in SC[label].get(idx, {}).get(dim, {}):
                a = (base.get(dim, {}).get(item) or {}).get("score")
                b = (p0s.get(dim, {}).get(item) or {}).get("score")
                if a == 0 and b == 0: missed.append((dim, item))
        if not missed: continue
        notes, report = read_workdir(wd)
        for dim, item in missed:
            tks = tokens(item)
            if not tks: continue
            kind, tok = tks[0]
            second = next((t for t in tks[1:] if t[0] in ("pct", "acro", "dnum", "name")), None)
            prim_rep = anchored(report, kind, tok)
            sec_rep = anchored(report, second[0], second[1]) if second else False
            if prim_rep and (second is None or sec_rep):
                fate = "in_report"
                if len(good) < 12 and kind in ("pct", "dnum"):
                    good.append((label, idx, dim, tok, item[:130]))
            elif prim_rep:
                fate = "in_report_weak"     # primary only, second missing
            elif anchored(notes, kind, tok):
                fate = "only_notes"
            else:
                fate = "nowhere"
            fk[kind][fate] += 1
            fd[dim][fate] += 1
    print("=" * 100)
    print(f"RUN = {label}")
    print("=" * 100)
    tot = collections.Counter()
    for k in ("pct", "acro", "dnum", "name", "num"):
        c = fk.get(k)
        if not c: continue
        s = sum(c.values()); tot.update(c)
        print(f"  {k:5s} n={s:5d}  in_report={c['in_report']:5d} ({c['in_report']/s:5.1%})  "
              f"weak={c['in_report_weak']:5d} ({c['in_report_weak']/s:5.1%})  "
              f"only_notes={c['only_notes']:5d} ({c['only_notes']/s:5.1%})  nowhere={c['nowhere']:5d} ({c['nowhere']/s:5.1%})")
    S = sum(tot.values())
    print(f"  TOTAL n={S}  in_report={tot['in_report']/S:.1%}  weak={tot['in_report_weak']/S:.1%}  "
          f"only_notes={tot['only_notes']/S:.1%}  nowhere={tot['nowhere']/S:.1%}")
    num = sum(sum(fk[k].values()) for k in ("pct", "dnum"))
    ni = fk["pct"]["in_report"] + fk["dnum"]["in_report"]
    nw_ = fk["pct"]["in_report_weak"] + fk["dnum"]["in_report_weak"]
    no = fk["pct"]["only_notes"] + fk["dnum"]["only_notes"]
    nn = fk["pct"]["nowhere"] + fk["dnum"]["nowhere"]
    print(f"  NUMERIC (pct+dnum) n={num}: in_report={ni/num:.1%} weak={nw_/num:.1%} only_notes={no/num:.1%} nowhere={nn/num:.1%}")
    print("\n  surviving in_report examples (numeric):")
    for e in good:
        print(f"    {e}")
    print()
