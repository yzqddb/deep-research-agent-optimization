import json, os, re, collections, statistics, math

B = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"
OUT = r"<HOST_WORKSPACE>\_analysis\diagnosis_v1.txt"
MODELS = ["ms_deepresearch_v2_baseline", "ms_deepresearch_v2_p0_v2_20"]
DIMS = ["info_recall", "analysis", "presentation"]
lines_out = []
def P(*a):
    s = " ".join(str(x) for x in a)
    lines_out.append(s)

def load(fn):
    d = {}
    for l in open(os.path.join(B, fn), encoding="utf-8"):
        l = l.strip()
        if not l: continue
        r = json.loads(l)
        sc = (r.get("result") or {}).get("scores") or {}
        if not sc: continue
        d[r["idx"]] = {dim: {k: (v.get("score") if isinstance(v, dict) else v)
                             for k, v in (sc.get(dim) or {}).items()} for dim in DIMS}
    return d

BL = load("result_ms_deepresearch_v2_baseline.jsonl")
P0 = load("result_ms_deepresearch_v2_p0_v2_20.jsonl")
M = {"ms_deepresearch_v2_baseline": BL, "ms_deepresearch_v2_p0_v2_20": P0}

# task metadata
meta = {}
for l in open(os.path.join(B, "tasks_and_rubrics.jsonl"), encoding="utf-8"):
    l = l.strip()
    if not l: continue
    o = json.loads(l)
    meta[o["idx"]] = (o["language"], o["theme"])

P("=" * 100)
P("SANITY: recompute dimension means from JSONL and compare to agg_compare CSVs")
P("=" * 100)
def rate(model, dim, idxs=None):
    ones = tot = 0
    for idx, dd in M[model].items():
        if idxs is not None and idx not in idxs: continue
        it = dd.get(dim) or {}
        for v in it.values():
            tot += 1
            if v == 1: ones += 1
    return ones, tot

for dim, csvname in [("info_recall", "inforecall"), ("analysis", "analysis"),
                     ("presentation", "presentation")]:
    P(f"\n[{dim}]  (agg file: agg_compare_{csvname}.csv)")
    for m in MODELS:
        o, n = rate(m, dim)
        P(f"   {m:34s} ones={o:6d} items={n:6d} rate={o/n:.6f}")
    # total pooled
for m in MODELS:
    o = n = 0
    for dim in DIMS:
        a, b = rate(m, dim); o += a; n += b
    P(f"\n[total pooled] {m:34s} ones={o:6d} items={n:6d} rate={o/n:.6f}")
# blocked (-1)
P("\n[blocked = score -1]")
for m in MODELS:
    c = t = 0
    for idx, dd in M[m].items():
        for dim in DIMS:
            for v in (dd.get(dim) or {}).values():
                t += 1
                if v == -1: c += 1
    P(f"   {m:34s} neg={c:5d} items={t:6d} rate={c/t:.6f}")

P("\n")
P("=" * 100)
P("STANDARDIZED MEAN: mean over tasks of per-task rate (equals pooled when item counts constant)")
P("=" * 100)
def task_rates(model, dim):
    out = {}
    for idx, dd in M[model].items():
        it = dd.get(dim) or {}
        if not it: continue
        out[idx] = sum(1 for v in it.values() if v == 1) / len(it)
    return out
for dim in DIMS + ["TOTAL"]:
    if dim == "TOTAL":
        tb = {i: sum(sum(1 for v in (BL[i][d] or {}).values() if v == 1) for d in DIMS) /
                 max(1, sum(len(BL[i][d] or {}) for d in DIMS)) for i in BL}
        tp = {i: sum(sum(1 for v in (P0[i][d] or {}).values() if v == 1) for d in DIMS) /
                 max(1, sum(len(P0[i][d] or {}) for d in DIMS)) for i in P0}
    else:
        tb, tp = task_rates("ms_deepresearch_v2_baseline", dim), task_rates("ms_deepresearch_v2_p0_v2_20", dim)
    common = sorted(set(tb) & set(tp))
    mb = statistics.mean(tb[i] for i in common)
    mp = statistics.mean(tp[i] for i in common)
    d = [tp[i] - tb[i] for i in common]
    sd = statistics.stdev(d)
    t = statistics.mean(d) / (sd / math.sqrt(len(d)))
    P(f"  {dim:13s} base={mb:.6f} p0={mp:.6f} delta={mp-mb:+.6f} sd={sd:.4f} t={t:+.2f}")

P("\n")
P("=" * 100)
P("PER-RUBRIC-ITEM TRANSITIONS (item text matched exactly between the two runs)")
P("=" * 100)
item_rows = []   # (idx, dim, item, b, p)
for idx in sorted(set(BL) & set(P0)):
    for dim in DIMS:
        bi = BL[idx].get(dim) or {}
        pi = P0[idx].get(dim) or {}
        for k in set(bi) | set(pi):
            item_rows.append((idx, dim, k, bi.get(k), pi.get(k)))
P(f"  matched item pairs: {len(item_rows)}")

def bucket(b, p):
    if b == 1 and p == 1: return "1->1"
    if b == 1 and p == 0: return "1->0 REGRESS"
    if b == 0 and p == 1: return "0->1 IMPROVE"
    if b == 0 and p == 0: return "0->0 both-miss"
    if b == -1 and p == -1: return "-1->-1 blocked"
    if b == -1: return f"-1->{p} unblocked"
    if p == -1: return f"{b}->-1 NEWBLOCK"
    return f"{b}->{p} other"

cnt = collections.Counter(bucket(r[3], r[4]) for r in item_rows)
for k, v in cnt.most_common():
    P(f"    {k:18s} {v:6d}  ({v/len(item_rows)*100:5.2f}%)")

P("\n  --- by dimension:")
for dim in DIMS:
    sub = [r for r in item_rows if r[1] == dim]
    c = collections.Counter(bucket(r[3], r[4]) for r in sub)
    P(f"    [{dim}] n={len(sub)}")
    for k in ("1->1", "1->0 REGRESS", "0->1 IMPROVE", "0->0 both-miss", "-1->-1 blocked"):
        P(f"        {k:18s} {c.get(k,0):6d}  ({c.get(k,0)/max(1,len(sub))*100:5.2f}%)")

P("\n")
P("=" * 100)
P("TASK-LEVEL NET: (#regressed - #improved) normalized; top movers")
P("=" * 100)
nets = {}
for idx in sorted(set(BL) & set(P0)):
    sub = [r for r in item_rows if r[0] == idx]
    reg = sum(1 for r in sub if bucket(r[3], r[4]) == "1->0 REGRESS")
    imp = sum(1 for r in sub if bucket(r[3], r[4]) == "0->1 IMPROVE")
    nets[idx] = (reg, imp, reg - imp, len(sub))
worst = sorted(nets.items(), key=lambda kv: -kv[1][2])[:18]
best = sorted(nets.items(), key=lambda kv: kv[1][2])[:18]
P("  WORST (reg - imp):")
for idx, (reg, imp, net, n) in worst:
    lg, th = meta.get(idx, ("?", "?"))
    P(f"    idx={idx:3d} {lg} {th[:24]:24s} reg={reg:3d} imp={imp:3d} net={net:+4d} items={n}")
P("  BEST (imp - reg):")
for idx, (reg, imp, net, n) in best:
    lg, th = meta.get(idx, ("?", "?"))
    P(f"    idx={idx:3d} {lg} {th[:24]:24s} reg={reg:3d} imp={imp:3d} net={net:+4d} items={n}")

P("\n")
P("=" * 100)
P("ITEM-TYPE KEYWORD BUCKETS: which KINDS of rubric items regress")
P("=" * 100)
KB = [
    ("IR: 'Clearly list'", lambda s: "clearly list" in s.lower()),
    ("IR: 'Clearly state'", lambda s: "clearly state" in s.lower()),
    ("IR: 'Clearly mention'/'Mention'", lambda s: bool(re.search(r"\b(clearly )?mention", s, re.I))),
    ("IR: names a document/number", lambda s: bool(re.search(r"(document:|recommendation:|project:|ISO/IEC|GS QKD|GR QKD|Y\.\d|X\.\d|P\d{4})", s))),
    ("IR: 'and state its content'", lambda s: "state its content" in s.lower()),
    ("IR: year/date present", lambda s: bool(re.search(r"\b(19|20)\d{2}\b", s))),
    ("IR: full name / acronym", lambda s: bool(re.search(r"full name|缩写|全名|acronym", s, re.I))),
    ("AN: Explain", lambda s: bool(re.search(r"\bexplain", s, re.I))),
    ("AN: Compare", lambda s: bool(re.search(r"\bcompar", s, re.I))),
    ("AN: Point out / identify", lambda s: bool(re.search(r"point out|identif", s, re.I))),
    ("AN: numeric/statistical", lambda s: bool(re.search(r"(mean|median|standard deviation|skewness|kurtosis|correlation|均值|标准差|偏度|峰度|相关系数)", s, re.I))),
    ("PR: table/structure", lambda s: bool(re.search(r"table|表|heading|标题|section|结构|organiz|organized|格式|format", s, re.I))),
    ("PR: professional/concise", lambda s: bool(re.search(r"professional|concise|专业|简洁|规范", s, re.I))),
    ("zh-language item", lambda s: bool(re.search(r"[\u4e00-\u9fff]", s))),
]
P(f"  {'bucket':38s} {'n':>6s} {'base1':>7s} {'p0_1':>7s} {'reg':>6s} {'imp':>6s} {'net':>6s}")
for name, f in KB:
    sub = [r for r in item_rows if f(r[2] or "")]
    if not sub: continue
    b1 = sum(1 for r in sub if r[3] == 1); p1 = sum(1 for r in sub if r[4] == 1)
    reg = sum(1 for r in sub if bucket(r[3], r[4]) == "1->0 REGRESS")
    imp = sum(1 for r in sub if bucket(r[3], r[4]) == "0->1 IMPROVE")
    P(f"  {name:38s} {len(sub):6d} {b1/len(sub):7.3f} {p1/len(sub):7.3f} {reg:6d} {imp:6d} {reg-imp:+6d}")

P("\n")
P("=" * 100)
P("REGRESSION vs REPORT LENGTH CHANGE")
P("=" * 100)
def rlen(d, idx, model):
    p = os.path.join(d, f"idx-{idx}.md")
    try:
        return len(open(p, encoding="utf-8", errors="ignore").read())
    except Exception:
        return None
RD = {MODELS[0]: os.path.join(B, "report_baseline", MODELS[0]),
      MODELS[1]: os.path.join(B, "report", MODELS[1])}
pairs = []
for idx in sorted(set(BL) & set(P0)):
    lb = rlen(RD[MODELS[0]], idx, MODELS[0]); lp = rlen(RD[MODELS[1]], idx, MODELS[1])
    if lb and lp and nets[idx][3]:
        pairs.append((lb, lp, nets[idx][2] / nets[idx][3], idx))
if pairs:
    dlen = [math.log(p[1] / p[0]) for p in pairs]
    dnet = [p[2] for p in pairs]
    m1, m2 = statistics.mean(dlen), statistics.mean(dnet)
    num = sum((a - m1) * (b - m2) for a, b in zip(dlen, dnet))
    den = math.sqrt(sum((a - m1) ** 2 for a in dlen) * sum((b - m2) ** 2 for b in dnet))
    P(f"  n={len(pairs)}  corr(log length ratio, net item delta) = {num/den:+.3f}")
    P(f"  mean log-length ratio = {m1:+.4f}  (i.e. p0 reports ~{(math.exp(m1)-1)*100:+.1f}% in length)")
    P("  --- tasks with largest length shrink and their net:")
    for lb, lp, net, idx in sorted(pairs, key=lambda p: p[1] / p[0])[:10]:
        P(f"    idx={idx:3d} len {lb:7d} -> {lp:7d} ({lp/lb-1:+6.1%})  net={net:+.3f}")

P("\n")
P("=" * 100)
P("THE HARD CEILING: items missed by BOTH runs (0->0)")
P("=" * 100)
both_miss = [r for r in item_rows if bucket(r[3], r[4]) == "0->0 both-miss"]
solved = [r for r in item_rows if bucket(r[3], r[4]) == "1->1"]
regr = [r for r in item_rows if bucket(r[3], r[4]) == "1->0 REGRESS"]
impr = [r for r in item_rows if bucket(r[3], r[4]) == "0->1 IMPROVE"]
n = len(item_rows)
P(f"  always-hit  1->1 : {len(solved):6d} ({len(solved)/n*100:5.2f}%)")
P(f"  always-miss 0->0 : {len(both_miss):6d} ({len(both_miss)/n*100:5.2f}%)   <-- ceiling")
P(f"  regressed   1->0 : {len(regr):6d} ({len(regr)/n*100:5.2f}%)")
P(f"  improved    0->1 : {len(impr):6d} ({len(impr)/n*100:5.2f}%)")
P(f"  churn (reg+imp) : {len(regr)+len(impr):6d} ({(len(regr)+len(impr))/n*100:5.2f}%)")
P("\n  --- always-miss by dimension:")
for dim in DIMS:
    sub = [r for r in item_rows if r[1] == dim]
    bm = sum(1 for r in sub if bucket(r[3], r[4]) == "0->0 both-miss")
    P(f"    {dim:13s} {bm:5d}/{len(sub):5d} = {bm/max(1,len(sub))*100:5.1f}%")
P("\n  --- sample of always-miss items (up to 40, truncated):")
for r in both_miss[:40]:
    lg, th = meta.get(r[0], ("?", "?"))
    P(f"    [{r[1][:4]}|{lg}|{r[0]:3d}] {(r[2] or '')[:150]}")

P("\n")
P("=" * 100)
P("SAMPLE REGRESSIONS (baseline 1 -> p0 0), up to 60")
P("=" * 100)
for r in regr[:60]:
    lg, th = meta.get(r[0], ("?", "?"))
    P(f"    [{r[1][:4]}|{lg}|{r[0]:3d}|{th[:18]}] {(r[2] or '')[:160]}")

P("\n")
P("=" * 100)
P("SAMPLE IMPROVEMENTS (baseline 0 -> p0 1), up to 40")
P("=" * 100)
for r in impr[:40]:
    lg, th = meta.get(r[0], ("?", "?"))
    P(f"    [{r[1][:4]}|{lg}|{r[0]:3d}|{th[:18]}] {(r[2] or '')[:160]}")

open(OUT, "w", encoding="utf-8").write("\n".join(lines_out))
print(f"wrote {OUT}  ({len(lines_out)} lines)")
