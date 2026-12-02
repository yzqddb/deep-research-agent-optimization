"""Verify agg_compare column ordering against the raw result jsonl files."""
import json, os

BASE = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"

def peek(path, want_idx):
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

for name in ("result_ms_deepresearch_v2_baseline.jsonl", "result_ms_deepresearch_v2_p0_v2_20.jsonl"):
    p = os.path.join(BASE, name)
    print("=" * 90)
    print(name, "size=", os.path.getsize(p))
    o = peek(p, 9)
    if o is None:
        print("  idx=9 NOT FOUND")
        continue
    print("  top-level keys:", list(o.keys()))
    for k, v in o.items():
        if isinstance(v, (str, int, float, bool)) or v is None:
            s = str(v)
            print(f"    {k} = {s[:120]}")
        elif isinstance(v, list):
            print(f"    {k} = list(len={len(v)})")
        elif isinstance(v, dict):
            print(f"    {k} = dict(keys={list(v.keys())[:15]})")
