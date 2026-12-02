"""Paired comparison of baseline vs p0_v2_20 per-item scores from agg_compare_*.csv."""
import csv, math, os, sys

BASE = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"
DIMS = ["total", "analysis", "inforecall", "presentation", "blocked"]

def load(dim):
    rows = []
    with open(os.path.join(BASE, f"agg_compare_{dim}.csv"), newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["idx"].strip() == "avg" or not r["idx"].strip():
                continue
            rows.append((int(r["idx"]), r["language"], r["theme"],
                         float(r["ms_deepresearch_v2_baseline"]),
                         float(r["ms_deepresearch_v2_p0_v2_20"])))
    return rows

print("=" * 100)
print("PAIRED ANALYSIS: baseline vs p0_v2_20  (n per dim, H0: mean diff = 0)")
print("=" * 100)
print(f"{'dim':<14}{'n':>4}{'base':>10}{'p0':>10}{'delta':>10}{'sd_diff':>10}{'t':>8}{'p(2)':>10}{'better':>8}{'worse':>7}{'tie':>6}")
results = {}
for dim in DIMS:
    rows = load(dim)
    d = [p - b for _, _, _, b, p in rows]
    n = len(d)
    md = sum(d) / n
    sd = math.sqrt(sum((x - md) ** 2 for x in d) / (n - 1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if sd else float("inf")
    t = md / se if se and se != float("inf") else 0.0
    # two-sided p via normal approx (n=132)
    p = math.erfc(abs(t) / math.sqrt(2))
    better = sum(1 for x in d if x > 1e-9)
    worse = sum(1 for x in d if x < -1e-9)
    tie = n - better - worse
    base = sum(b for _, _, _, b, _ in rows) / n
    p0 = sum(x for _, _, _, _, x in rows) / n
    results[dim] = (rows, d, md, t, p)
    print(f"{dim:<14}{n:>4}{base:>10.4f}{p0:>10.4f}{md:>+10.4f}{sd:>10.4f}{t:>8.2f}{p:>10.4f}{better:>8}{worse:>7}{tie:>6}")

# breakdown by language and by theme for total
rows, d, md, t, p = results["total"]
print()
print("=" * 100)
print("TOTAL by language")
print("=" * 100)
for lang in ("en", "zh"):
    sub = [(b, q) for (i, l, th, b, q) in rows if l == lang]
    dl = [q - b for b, q in sub]
    n = len(dl); m = sum(dl) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in dl) / (n - 1))
    print(f"  {lang}: n={n:>3} base={sum(b for b,_ in sub)/n:.4f} p0={sum(q for _,q in sub)/n:.4f} "
          f"delta={m:+.4f} t={m/(sd/math.sqrt(n)):+.2f} better={sum(1 for x in dl if x>1e-9)} worse={sum(1 for x in dl if x<-1e-9)}")

print()
print("=" * 100)
print("TOTAL by theme (sorted by delta)")
print("=" * 100)
themes = {}
for (i, l, th, b, q) in rows:
    themes.setdefault(th, []).append((b, q))
agg = []
for th, sub in themes.items():
    n = len(sub); m = sum(q - b for b, q in sub) / n
    agg.append((m, th, n, sum(b for b, _ in sub) / n, sum(q for _, q in sub) / n))
agg.sort()
for m, th, n, b, q in agg:
    print(f"  {th:<22} n={n:>3} base={b:.4f} p0={q:.4f} delta={m:+.4f}")

print()
print("=" * 100)
print("LARGEST REGRESSIONS (total)")
print("=" * 100)
rs = sorted(rows, key=lambda r: r[4] - r[3])
for i, l, th, b, q in rs[:12]:
    print(f"  idx={i:<4} {l} {th:<22} base={b:.4f} p0={q:.4f} delta={q-b:+.4f}")
print("LARGEST IMPROVEMENTS (total)")
for i, l, th, b, q in rs[-12:][::-1]:
    print(f"  idx={i:<4} {l} {th:<22} base={b:.4f} p0={q:.4f} delta={q-b:+.4f}")

# correlation of delta with baseline score (regression to mean?)
import statistics
bx = [b for _, _, _, b, _ in rows]; dy = [q - b for _, _, _, b, q in rows]
mbx = sum(bx) / len(bx); mdy = sum(dy) / len(dy)
cov = sum((a - mbx) * (c - mdy) for a, c in zip(bx, dy)) / (len(bx) - 1)
r = cov / (statistics.stdev(bx) * statistics.stdev(dy))
print()
print(f"corr(baseline_score, delta) = {r:+.3f}   (negative => regression to the mean)")
