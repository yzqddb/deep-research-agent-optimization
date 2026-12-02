import json, collections, os, sys

B = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"

files = [
    "result_ms_deepresearch_v2_baseline.jsonl",
    "result_ms_deepresearch_v2_p0_v2_20.jsonl",
    "merged_compare.jsonl",
    "result.jsonl",
    "result_fix_idx_91_v2.jsonl",
    "result_fix_idx_91_105_111.jsonl",
]

def dims(res):
    out = {}
    for d in ("info_recall", "analysis", "presentation"):
        items = res.get(d) or {}
        if not isinstance(items, dict):
            continue
        vals = []
        for v in items.values():
            if isinstance(v, dict):
                vals.append(v.get("score"))
            else:
                vals.append(v)
        vals = [v for v in vals if isinstance(v, (int, float))]
        out[d] = (sum(1 for v in vals if v == 1), len(vals))
    return out

for fn in files:
    p = os.path.join(B, fn)
    if not os.path.exists(p):
        print(f"--- {fn}: MISSING"); continue
    lines = open(p, encoding="utf-8").read().splitlines()
    lines = [l for l in lines if l.strip()]
    recs = []
    bad = 0
    for l in lines:
        try:
            recs.append(json.loads(l))
        except Exception:
            bad += 1
    keys = collections.Counter((r.get("model"), r.get("idx")) for r in recs)
    errs = sum(1 for r in recs if "error" in (r.get("result") or {}))
    print(f"--- {fn}")
    print(f"    lines={len(lines)} parsed={len(recs)} unparsable={bad} unique(model,idx)={len(keys)} error-lines={errs}")
    dup = collections.Counter(keys.values())
    print(f"    multiplicity histogram {{mult: count}}: {dict(sorted(dup.items()))}")
    models = collections.Counter(r.get("model") for r in recs)
    print(f"    models: {dict(models)}")
    # per-model item totals (sum over lines)
    agg = collections.defaultdict(lambda: [0, 0])
    for r in recs:
        res = r.get("result") or {}
        if "error" in res: continue
        for d, (o, n) in dims(res).items():
            agg[(r.get('model'), d)][0] += o
            agg[(r.get('model'), d)][1] += n
    for k in sorted(agg, key=lambda x: (str(x[0]), x[1])):
        o, n = agg[k]
        print(f"      {k[0]:38s} {k[1]:13s} ones={o:6d} items={n:6d} rate={o/n if n else float('nan'):.6f}")
    # samples of the raw value shape
    if recs:
        r0 = recs[0]
        res0 = (r0.get("result") or {})
        ir = (res0.get("scores") or {}).get("info_recall") or {}
        try:
            k0 = next(iter(ir))
            print(f"    sample info_recall['{k0[:40]}...'] = {json.dumps(ir[k0], ensure_ascii=False)[:200]}")
        except StopIteration:
            print("    sample info_recall: EMPTY")
