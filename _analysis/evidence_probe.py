import os, re, glob, json

R = r"<HOST_WORKSPACE>\ms-agent\ms-agent\eval\dr_bench\results"
RUNS = {
    "baseline": os.path.join(R, "runs_baseline", "ms_deepresearch_v2_baseline"),
    "p0_v2_20": os.path.join(R, "runs_p0_v2_20", "ms_deepresearch_v2_p0_v2"),
}

PROBES = {
    "task1+ (idx2)": [
        (r"47\s?%|47 percent", "RSBY 47% non-poor"),
        (r"68\s?%", "MGNREGS 68% poorest quintile uncovered"),
        (r"40\s?%", "Tamil Nadu 40% participation"),
        (r"Rashtriya Swasthya Bima Yojana|RSBY", "RSBY name"),
        (r"Janani Suraksha|JSY", "JSY name"),
        (r"Food[- ]for[- ]Education", "FFE name"),
        (r"Dalit Child Grant", "Dalit Child Grant"),
        (r"one[- ]third|三分之一", "one-third labor appropriation"),
        (r"Panchnagaram", "Panchnagaram village"),
        (r"non[- ]poor", "non-poor"),
    ],
}

def load_store(workdir):
    buckets = {"notes": [], "analyses": [], "conclusions": [], "report": [], "index": []}
    for name, pat in (("notes", "evidence/notes/*.md"), ("analyses", "evidence/analyses/*.md"),
                      ("conclusions", "evidence/conclusions/*.md")):
        for f in glob.glob(os.path.join(workdir, *pat.split("/"))):
            buckets[name].append((os.path.basename(f), open(f, encoding="utf-8", errors="ignore").read()))
    for f in (os.path.join(workdir, "final_report.md"), os.path.join(workdir, "reports", "report.md")):
        if os.path.exists(f):
            buckets["report"].append((os.path.basename(f), open(f, encoding="utf-8", errors="ignore").read()))
    ix = os.path.join(workdir, "evidence", "index.json")
    if os.path.exists(ix):
        buckets["index"].append(("index.json", open(ix, encoding="utf-8", errors="ignore").read()))
    return buckets

for label, root in RUNS.items():
    wd = os.path.join(root, "task1+")
    if not os.path.isdir(wd):
        print(f"[skip] {wd}"); continue
    st = load_store(wd)
    print("=" * 100)
    print(f"RUN={label}  workdir=task1+")
    print(f"  notes={len(st['notes'])}  analyses={len(st['analyses'])}  conclusions={len(st['conclusions'])}")
    nchars = sum(len(t) for _, t in st["notes"])
    print(f"  notes total chars={nchars:,}  report chars={sum(len(t) for _, t in st['report']):,}  index chars={sum(len(t) for _, t in st['index']):,}")
    for pat, desc in PROBES["task1+ (idx2)"]:
        rx = re.compile(pat, re.I)
        hit = {k: sum(1 for _, t in v if rx.search(t)) for k, v in st.items()}
        where = ", ".join(f"{k}={n}" for k, n in hit.items() if n)
        print(f"    {desc:42s} -> {where if where else 'NOT FOUND anywhere'}")
    print()
