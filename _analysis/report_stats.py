import os, json, glob, statistics

B = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"
DIRS = {
    "baseline (report_baseline/ms_deepresearch_v2_baseline)":
        os.path.join(B, "report_baseline", "ms_deepresearch_v2_baseline"),
    "p0       (report/ms_deepresearch_v2_p0_v2_20)":
        os.path.join(B, "report", "ms_deepresearch_v2_p0_v2_20"),
}

print("=" * 90)
print("REPORT FILE LENGTHS  (chars decoded utf-8, and raw bytes)")
print("=" * 90)
stats = {}
for name, d in DIRS.items():
    fs = sorted(glob.glob(os.path.join(d, "idx-*.md")))
    chars, bytes_, per_idx = [], [], {}
    for f in fs:
        raw = open(f, "rb").read()
        txt = raw.decode("utf-8", errors="ignore")
        bytes_.append(len(raw)); chars.append(len(txt))
        m = os.path.basename(f)[4:-3]
        try: per_idx[int(m)] = len(txt)
        except Exception: pass
    stats[name] = per_idx
    print(f"\n{name}")
    print(f"  files={len(fs)}  chars: min={min(chars)} max={max(chars)} mean={statistics.mean(chars):.0f} total={sum(chars)}")
    print(f"                   bytes: min={min(bytes_)} max={max(bytes_)} mean={statistics.mean(bytes_):.0f} total={sum(bytes_)}")
    lo = min(per_idx, key=per_idx.get); hi = max(per_idx, key=per_idx.get)
    print(f"  shortest idx-{lo}.md = {per_idx[lo]}   longest idx-{hi}.md = {per_idx[hi]}")

a, b = list(stats.values())
common = sorted(set(a) & set(b))
print(f"\npairwise over {len(common)} common idx values:")
print(f"  mean chars baseline={statistics.mean(a[i] for i in common):.0f}  p0={statistics.mean(b[i] for i in common):.0f}")
diffs = [b[i] - a[i] for i in common]
print(f"  mean delta = {statistics.mean(diffs):+.0f} chars   median delta = {statistics.median(diffs):+.0f}")
print(f"  p0 shorter in {sum(1 for x in diffs if x < 0)}/{len(common)} tasks, longer in {sum(1 for x in diffs if x > 0)}")

# usage totals from result files
print("\n" + "=" * 90)
print("JUDGE TOKEN USAGE PER FULL PASS (from result file usage_summary)")
print("=" * 90)
for fn in ("result_ms_deepresearch_v2_baseline.jsonl", "result_ms_deepresearch_v2_p0_v2_20.jsonl", "result.jsonl"):
    p = os.path.join(B, fn)
    tt = ti = to = th = 0; n = 0
    for l in open(p, encoding="utf-8"):
        l = l.strip()
        if not l: continue
        r = json.loads(l); u = (r.get("result") or {}).get("usage_summary") or {}
        if not u: continue
        n += 1
        tt += u.get("total_tokens") or 0; ti += u.get("input_tokens") or 0
        to += u.get("output_tokens") or 0; th += u.get("thoughts_tokens") or 0
    print(f"  {fn:45s} tasks={n:4d} total={tt:>10,} in={ti:>10,} out={to:>9,} thoughts={th:>8,}")
