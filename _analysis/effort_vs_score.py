"""Does more retrieval effort buy score? Correlate per-task searcher-tool fan-out
with per-task macro total, within each arm and on the paired deltas."""
import json, os, statistics as st
from pathlib import Path

BENCH = Path(r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II")
MA = Path(r"<HOST_WORKSPACE>\ms-agent\ms-agent\eval\dr_bench\results")

ARMS = {
    "baseline": (BENCH / "result_ms_deepresearch_v2_baseline.jsonl", MA / "runs_baseline" / "ms_deepresearch_v2_baseline"),
    "p0":       (BENCH / "result_ms_deepresearch_v2_p0_v2_20.jsonl",  MA / "runs_p0_v2_20" / "ms_deepresearch_v2_p0_v2"),
}

tasks = {}
with open(BENCH / "tasks_and_rubrics.jsonl", encoding="utf-8") as f:
    for line in f:
        o = json.loads(line)
        tasks[int(o["idx"])] = o

def per_task_total(scores):
    ones = items = 0
    for dim, d in scores.items():
        for k, v in d.items():
            items += 1
            if v.get("score") == 1:
                ones += 1
    return ones / items if items else None, items

def searcher_counts(root):
    out = {}
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d, ".ms_agent", "workflow_stats.json")
        if not os.path.exists(p):
            continue
        # map task dir name -> idx via raw_data is unreliable; use ms_agent.log marker
        try:
            j = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        n = sum(1 for e in j if e.get("event") == "agent_tool" and e.get("tool_name") == "searcher_tool")
        out[d] = n
    return out

# need task-dir-name -> idx mapping; the dirs are named by task id, and tasks_and_rubrics has both
id2idx = {o["id"]: int(o["idx"]) for o in tasks.values()}

data = {}
for arm, (resf, wroot) in ARMS.items():
    sc = searcher_counts(wroot)
    per = {}
    with open(resf, encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            idx = int(o["idx"])
            r = o.get("result") or {}
            if "scores" not in r:
                continue
            tot, items = per_task_total(r["scores"])
            per[idx] = tot
    data[arm] = {"scores": per, "searchers": {id2idx[k]: v for k, v in sc.items() if k in id2idx}}

def pearson(xs, ys):
    n = len(xs)
    if n < 3: return None, None
    mx, my = sum(xs)/n, sum(ys)/n
    sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sxx = sum((x-mx)**2 for x in xs) ** .5
    syy = sum((y-my)**2 for y in ys) ** .5
    if sxx == 0 or syy == 0: return None, None
    r = sxy/(sxx*syy)
    t = r*((n-2)/(1-r*r))**.5 if abs(r) < 1 else float('inf')
    return r, t

def spearman(xs, ys):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        rk = [0.0]*len(v)
        i = 0
        while i < len(order):
            j = i
            while j+1 < len(order) and v[order[j+1]] == v[order[i]]:
                j += 1
            avg = (i+j)/2 + 1
            for k in range(i, j+1):
                rk[order[k]] = avg
            i = j+1
        return rk
    return pearson(rank(xs), rank(ys))

print("=" * 96)
print("RETRIEVAL EFFORT vs SCORE")
print("=" * 96)
for arm in ARMS:
    idxs = sorted(set(data[arm]["scores"]) & set(data[arm]["searchers"]))
    xs = [data[arm]["searchers"][i] for i in idxs]
    ys = [data[arm]["scores"][i] for i in idxs]
    r, t = pearson(xs, ys); rs, ts = spearman(xs, ys)
    print(f"\n{arm}: n={len(idxs)}  searchers mean={st.mean(xs):.2f}  score mean={st.mean(ys):.4f}")
    print(f"   pearson  r={r:+.3f} (t={t:+.2f})   spearman rho={rs:+.3f} (t={ts:+.2f})")

# paired deltas
idxs = sorted(set(data['baseline']['scores']) & set(data['p0']['scores']))
dx = [data['p0']['searchers'][i] - data['baseline']['searchers'][i] for i in idxs]
ds = [data['p0']['scores'][i] - data['baseline']['scores'][i] for i in idxs]
r, t = pearson(dx, ds); rs, ts = spearman(dx, ds)
print(f"\nPAIRED delta: n={len(idxs)}  mean d_searchers={st.mean(dx):+.2f}  mean d_score={st.mean(ds):+.4f}")
print(f"   pearson r={r:+.3f} (t={t:+.2f})   spearman rho={rs:+.3f} (t={ts:+.2f})")

# quartile view: by p0 searcher count bucket
print("\nmean score by searcher-call bucket:")
for arm in ARMS:
    buckets = {}
    for i in sorted(set(data[arm]['scores']) & set(data[arm]['searchers'])):
        n = data[arm]['searchers'][i]
        b = '1-2' if n <= 2 else '3-4' if n <= 4 else '5-6' if n <= 6 else '7+'
        buckets.setdefault(b, []).append(data[arm]['scores'][i])
    line = "  ".join(f"{b}: n={len(v)} score={st.mean(v):.4f}" for b, v in sorted(buckets.items()))
    print(f"  {arm:9s} {line}")
