"""Where do the always-missed facts die?
For every task, take the info_recall/analysis rubric items BOTH runs scored 0,
extract their distinctive tokens (numbers, percentages, proper nouns),
and test whether each token appears in: evidence notes / evidence index / final report.
"""
import os, re, json, glob, collections, statistics

B = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"
R = r"<HOST_WORKSPACE>\ms-agent\ms-agent\eval\dr_bench\results"
RUNS = {
    "baseline": (os.path.join(B, "result_ms_deepresearch_v2_baseline.jsonl"),
                 os.path.join(R, "runs_baseline", "ms_deepresearch_v2_baseline")),
    "p0":       (os.path.join(B, "result_ms_deepresearch_v2_p0_v2_20.jsonl"),
                 os.path.join(R, "runs_p0_v2_20", "ms_deepresearch_v2_p0_v2")),
}

# ---- idx -> task id
idx2id = {}
for line in open(os.path.join(B, "tasks_and_rubrics.jsonl"), encoding="utf-8"):
    line = line.strip()
    if line:
        o = json.loads(line); idx2id[o["idx"]] = o["id"]

def load_scores(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line: continue
        o = json.loads(line)
        out[o["idx"]] = o["result"]["scores"]
    return out

SC = {k: load_scores(v[0]) for k, v in RUNS.items()}

PCT = re.compile(r"\d[\d,]*(?:\.\d+)?\s?%")
NUM = re.compile(r"\d[\d,]*(?:[.,]\d+)?")
PROPN = re.compile(r"\b[A-Z][a-zA-Z]{2,}(?:\s+(?:of|the|and|for)?\s*[A-Z][a-zA-Z]{2,})+\b")

def tokens(text):
    toks = set()
    for m in PCT.findall(text):
        toks.add(("pct", re.sub(r"\s", "", m)))
    for m in NUM.findall(text):
        c = m.replace(",", "")
        if len(c.replace(".", "")) >= 2 and c not in ("1", "2"):
            toks.add(("num", c))
    if not re.search(r"[\u4e00-\u9fff]", text):
        for m in PROPN.findall(text):
            toks.add(("name", re.sub(r"\s+", " ", m).strip()))
    return toks

def read_workdir(wd):
    blobs = {"notes": [], "index": [], "report": []}
    for f in glob.glob(os.path.join(wd, "evidence", "notes", "*.md")) + \
             glob.glob(os.path.join(wd, "evidence", "analyses", "*.md")) + \
             glob.glob(os.path.join(wd, "evidence", "conclusions", "*.md")):
        blobs["notes"].append(open(f, encoding="utf-8", errors="ignore").read())
    ix = os.path.join(wd, "evidence", "index.json")
    if os.path.exists(ix):
        blobs["index"].append(open(ix, encoding="utf-8", errors="ignore").read())
    for f in (os.path.join(wd, "final_report.md"), os.path.join(wd, "reports", "report.md")):
        if os.path.exists(f):
            blobs["report"].append(open(f, encoding="utf-8", errors="ignore").read())
    return {k: "\n".join(v) for k, v in blobs.items()}

idx_list = sorted(idx2id)
print(f"tasks: {len(idx_list)}")

agg = collections.Counter()
per_task = {}
sizes = collections.defaultdict(list)
for label, (_, root) in RUNS.items():
    for idx in idx_list:
        tid = idx2id[idx]
        wd = os.path.join(root, tid)
        if not os.path.isdir(wd):
            continue
        blobs = read_workdir(wd)
        sizes[label].append((idx, len(blobs["notes"]), len(blobs["index"]), len(blobs["report"])))

print("\n" + "=" * 100)
print("EVIDENCE vs REPORT VOLUME (per task, chars)")
print("=" * 100)
for label in RUNS:
    s = sizes[label]
    if not s: continue
    print(f"  {label:9s} n={len(s):3d}  notes mean={statistics.mean(x[1] for x in s):>9,.0f}  "
          f"index mean={statistics.mean(x[2] for x in s):>8,.0f}  report mean={statistics.mean(x[3] for x in s):>8,.0f}  "
          f"ratio notes/report={statistics.mean(x[1]/max(x[3],1) for x in s):.2f}")

print("\n" + "=" * 100)
print("FATE OF TOKENS IN ALWAYS-MISS ITEMS  (both runs scored the item 0)")
print("=" * 100)
print("  bucket meanings:  in_report = token present in final report")
print("                    only_notes = present in evidence notes but NOT in report")
print("                    nowhere    = absent from notes, index and report")
print()
for label, (_, root) in RUNS.items():
    seen_report = only_notes = nowhere = 0
    total_tok = 0
    for idx in idx_list:
        tid = idx2id[idx]
        wd = os.path.join(root, tid)
        if not os.path.isdir(wd): continue
        sc = SC[label].get(idx, {})
        base = SC["baseline"].get(idx, {}); p0 = SC["p0"].get(idx, {})
        missed = []
        for dim in ("info_recall", "analysis"):
            for item in sc.get(dim, {}):
                a = (base.get(dim, {}).get(item) or {}).get("score")
                b = (p0.get(dim, {}).get(item) or {}).get("score")
                if a == 0 and b == 0:
                    missed.append(item)
        if not missed: continue
        blobs = read_workdir(wd)
        nb, ib, rb = blobs["notes"], blobs["index"], blobs["report"]
        for item in missed:
            for kind, tok in tokens(item):
                total_tok += 1
                if tok in rb:        seen_report += 1
                elif tok in nb or tok in ib: only_notes += 1
                else:                nowhere += 1
    tot = max(total_tok, 1)
    print(f"  {label:9s} tokens={total_tok:,}")
    print(f"      in_report   {seen_report:>7,}  ({seen_report/tot:6.1%})")
    print(f"      only_notes  {only_notes:>7,}  ({only_notes/tot:6.1%})   <-- collected but dropped before/at writing")
    print(f"      nowhere     {nowhere:>7,}  ({nowhere/tot:6.1%})   <-- never retrieved at all")
    print()
