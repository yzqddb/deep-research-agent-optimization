"""Dump scores for a specific idx from a result jsonl."""
import json, os, sys

BASE = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"

def find(path, want_idx):
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except Exception:
                continue
            if str(o.get("idx")) == str(want_idx):
                return o
    return None

for want in (9, 36, 91):
    print("#" * 90)
    print("IDX", want)
    for name in ("result_ms_deepresearch_v2_baseline.jsonl", "result_ms_deepresearch_v2_p0_v2_20.jsonl"):
        o = find(os.path.join(BASE, name), want)
        if o is None:
            print(f"  {name}: NOT FOUND")
            continue
        res = o["result"]
        sc = res.get("scores")
        print(f"  --- {name}")
        if isinstance(sc, dict):
            for k, v in sc.items():
                if isinstance(v, dict):
                    print(f"      {k}: dict keys={list(v.keys())}")
                    for k2, v2 in v.items():
                        if not isinstance(v2, (dict, list)):
                            print(f"          {k2} = {v2}")
                elif isinstance(v, list):
                    print(f"      {k}: list(len={len(v)}) sample={str(v[:2])[:200]}")
                else:
                    print(f"      {k} = {v}")
        else:
            print("      scores =", str(sc)[:400])
