"""Fixed: per-run accumulators. Plus context verification of 'in_report' hits."""
import os, re, json, glob, collections, random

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

def read_workdir(wd):
    n = [open(f, encoding="utf-8", errors="ignore").read()
         for f in glob.glob(os.path.join(wd, "evidence", "notes", "*.md")) +
                  glob.glob(os.path.join(wd, "evidence", "analyses", "*.md")) +
                  glob.glob(os.path.join(wd, "evidence", "conclusions", "*.md"))]
    ix = os.path.join(wd, "evidence", "index.json")
    if os.path.exists(ix): n.append(open(ix, encoding="utf-8", errors="ignore").read())
    notes = "\n".join(n)
    r = [open(f, encoding="utf-8", errors="ignore").read()
         for f in (os.path.join(wd, "final_report.md"), os.path.join(wd, "reports", "report.md"))
         if os.path.exists(f)]
    return notes, "\n".join(r)

PCT  = re.compile(r"\d[\d,]*(?:\.\d+)?\s?%")
ACRO = re.compile(r"\b[A-Z]{3,}(?:[-/][A-Z0-9]+)*\b")
NAME = re.compile(r"\b[A-Z][a-z]{2,}(?:\s+(?:of|the|and|for|in)?\s*[A-Z][a-z]{2,})+\b")
DNUM = re.compile(r"\d[\d,]*\.\d+")
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
NUM  = re.compile(r"\d[\d,]*")
ORDER = {"pct": 0, "acro": 1, "name": 2, "dnum": 3, "year": 4, "num": 5}
def primary(text):
    """most distinctive token"""
    cands = []
    for m in PCT.findall(text):  cands.append(("pct", re.sub(r"\s","",m)))
    for m in ACRO.findall(text): cands.append(("acro", m))
    if not re.search(r"[\u4e00-\u9fff]", text):
        for m in NAME.findall(text): cands.append(("name", re.sub(r"\s+"," ",m).strip()))
    for m in DNUM.findall(text): cands.append(("dnum", m))
    for m in YEAR.findall(text): cands.append(("year", m))
    for m in NUM.findall(text):
        c = m.replace(",", "")
        if len(c) >= 2: cands.append(("num", c))
    if not cands: return None
    cands.sort(key=lambda kt: ORDER[kt[0]])
    return cands[0]

summary = {}
ctx_samples = []
for label, (_, root) in RUNS.items():
    fate_by_kind = collections.defaultdict(collections.Counter)
    fate_by_dim = collections.defaultdict(collections.Counter)
    nfiles = 0
    for idx in sorted(idx2id):
        wd = os.path.join(root, idx2id[idx])
        if not os.path.isdir(wd): continue
        nfiles += 1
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
            pr = primary(item)
            if not pr: continue
            kind, tok = pr
            if tok in report:
                fate = "in_report"
                if kind in ("pct", "dnum") and len(ctx_samples) < 14 and random.random() < 0.06:
                    i = report.find(tok)
                    ctx_samples.append((label, idx, dim, kind, tok, item[:150], report[max(0,i-160):i+120].replace("\n", " ")))
            elif tok in notes: fate = "only_notes"
            else:              fate = "nowhere"
            fate_by_kind[kind][fate] += 1
            fate_by_dim[dim][fate] += 1
    summary[label] = (fate_by_kind, fate_by_dim, nfiles)

print("=" * 100)
print("PER-RUN fate of the most distinctive token of always-missed items")
print("=" * 100)
for label, (fk, fd, nf) in summary.items():
    print(f"\n--- RUN = {label}   workdirs found = {nf}")
    tot = collections.Counter()
    for k in ("pct", "acro", "name", "dnum", "year", "num"):
        c = fk.get(k)
        if not c: continue
        s = sum(c.values()); tot.update(c)
        print(f"   {k:5s} n={s:5d}   in_report={c['in_report']/s:6.1%}  only_notes={c['only_notes']/s:6.1%}  nowhere={c['nowhere']/s:6.1%}")
    S = sum(tot.values())
    print(f"   TOTAL n={S:5d}   in_report={tot['in_report']/S:6.1%}  only_notes={tot['only_notes']/S:6.1%}  nowhere={tot['nowhere']/S:6.1%}")
    n_numeric = fk["pct"]["in_report"]+fk["pct"]["only_notes"]+fk["pct"]["nowhere"] + fk["dnum"]["in_report"]+fk["dnum"]["only_notes"]+fk["dnum"]["nowhere"]
    ni = fk["pct"]["in_report"] + fk["dnum"]["in_report"]
    no = fk["pct"]["only_notes"] + fk["dnum"]["only_notes"]
    nw = fk["pct"]["nowhere"] + fk["dnum"]["nowhere"]
    print(f"   NUMERIC facts (pct+dnum) n={n_numeric}: in_report={ni/n_numeric:.1%} only_notes={no/n_numeric:.1%} nowhere={nw/n_numeric:.1%}")

print("\n" + "=" * 100)
print("CONTEXT CHECK: is the percentage in the report actually the same statistic?")
print("=" * 100)
for label, idx, dim, kind, tok, item, ctx in ctx_samples:
    print(f"\n  [{label}] idx={idx} {dim} tok={tok!r}")
    print(f"    RUBRIC ITEM : {item}")
    print(f"    REPORT CTX  : ...{ctx}...")
