"""Per-ITEM attribution of always-missed rubric items.
For each item both runs scored 0, pick its most distinctive token and ask where it lives:
  in_report / only_notes / nowhere.
Token kinds, most->least distinctive:
  pct   : 47%, 12.5%
  acro  : RSBY, MGNREGS, JSY, PMT
  name  : multi-word Title Case phrase (English items only)
  dnum  : number with a decimal point (17.0, 9980, 39.8)
  year  : 19xx/20xx
  num   : everything else (noisy)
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

PCT  = re.compile(r"\d[\d,]*(?:\.\d+)?\s?%")
ACRO = re.compile(r"\b[A-Z]{3,}(?:[-/][A-Z0-9]+)*\b")
NAME = re.compile(r"\b[A-Z][a-z]{2,}(?:\s+(?:of|the|and|for|in)?\s*[A-Z][a-z]{2,})+\b")
DNUM = re.compile(r"\d[\d,]*\.\d+")
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")
NUM  = re.compile(r"\d[\d,]*")

def candidates(text):
    """return list of (kind, token) in descending distinctiveness"""
    out, seen = [], set()
    def add(kind, tok):
        tok = re.sub(r"\s+", "", tok)
        if (kind, tok) not in seen:
            seen.add((kind, tok)); out.append((kind, tok))
    for m in PCT.findall(text):  add("pct", m)
    for m in ACRO.findall(text): add("acro", m)
    if not re.search(r"[\u4e00-\u9fff]", text):
        for m in NAME.findall(text): add("name", m)
    for m in DNUM.findall(text): add("dnum", m)
    for m in YEAR.findall(text): add("year", m)
    for m in NUM.findall(text):
        c = m.replace(",", "")
        if len(c) >= 2: add("num", c)
    order = {"pct": 0, "acro": 1, "name": 2, "dnum": 3, "year": 4, "num": 5}
    out.sort(key=lambda kt: order[kt[0]])
    return out

def read_workdir(wd):
    n = []
    for f in glob.glob(os.path.join(wd, "evidence", "notes", "*.md")) + \
             glob.glob(os.path.join(wd, "evidence", "analyses", "*.md")) + \
             glob.glob(os.path.join(wd, "evidence", "conclusions", "*.md")):
        n.append(open(f, encoding="utf-8", errors="ignore").read())
    ix = os.path.join(wd, "evidence", "index.json")
    if os.path.exists(ix): n.append(open(ix, encoding="utf-8", errors="ignore").read())
    notes = "\n".join(n)
    r = []
    for f in (os.path.join(wd, "final_report.md"), os.path.join(wd, "reports", "report.md")):
        if os.path.exists(f): r.append(open(f, encoding="utf-8", errors="ignore").read())
    return notes, "\n".join(r)

kinds = collections.Counter()
fate_by_kind = collections.defaultdict(collections.Counter)
fate_by_dim = collections.defaultdict(collections.Counter)
examples = collections.defaultdict(list)
per_task = {}

for label, (_, root) in RUNS.items():
    for idx in sorted(idx2id):
        wd = os.path.join(root, idx2id[idx])
        if not os.path.isdir(wd): continue
        base, p0 = SC["baseline"].get(idx, {}), SC["p0"].get(idx, {})
        missed = []
        for dim in ("info_recall", "analysis", "presentation"):
            for item in SC[label].get(idx, {}).get(dim, {}):
                a = (base.get(dim, {}).get(item) or {}).get("score")
                b = (p0.get(dim, {}).get(item) or {}).get("score")
                if a == 0 and b == 0:
                    missed.append((dim, item))
        if not missed: continue
        notes, report = read_workdir(wd)
        nrep = 0
        for dim, item in missed:
            cands = candidates(item)
            if not cands: continue
            kind, tok = cands[0]
            kinds[kind] += 1
            if tok in report:      fate = "in_report"; nrep += 1
            elif tok in notes:     fate = "only_notes"
            else:                  fate = "nowhere"
            fate_by_kind[kind][fate] += 1
            fate_by_dim[dim][fate] += 1
            if len(examples[f"{label}|{fate}|{kind}"]) < 2:
                examples[f"{label}|{fate}|{kind}"].append((idx, dim, tok, item[:110]))
        per_task[idx] = nrep

print("=" * 100)
print("DISTINCTIVE-TOKEN FATE FOR ALWAYS-MISSED ITEMS  (primary token of each item)")
print("=" * 100)
for label in RUNS:
    print(f"\n--- RUN = {label}")
    tot = collections.Counter()
    for k in ("pct", "acro", "name", "dnum", "year", "num"):
        c = fate_by_kind.get(k)
        if not c: continue
        s = sum(c.values()); tot.update(c)
        print(f"   {k:5s} n={s:5d}   in_report={c['in_report']/s:6.1%}  only_notes={c['only_notes']/s:6.1%}  nowhere={c['nowhere']/s:6.1%}")
    S = sum(tot.values())
    print(f"   TOTAL n={S:5d}   in_report={tot['in_report']/S:6.1%}  only_notes={tot['only_notes']/S:6.1%}  nowhere={tot['nowhere']/S:6.1%}")
    print(f"   by dim:")
    for d, c in fate_by_dim.items():
        s = sum(c.values())
        print(f"      {d:13s} n={s:5d}  in_report={c['in_report']/s:6.1%}  only_notes={c['only_notes']/s:6.1%}  nowhere={c['nowhere']/s:6.1%}")

print("\n" + "=" * 100)
print("EXAMPLES: pct / acro items judged 0 although the token IS in the report")
print("=" * 100)
for key in sorted(examples):
    if key.startswith("baseline|in_report|pct") or key.startswith("baseline|in_report|acro"):
        print(f"\n  [{key}]")
        for idx, dim, tok, txt in examples[key]:
            print(f"     idx={idx} {dim} tok={tok!r}\n        {txt}")
