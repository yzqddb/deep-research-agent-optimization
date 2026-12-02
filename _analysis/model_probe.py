import os, json, urllib.request, urllib.error, glob, datetime, collections

B = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"

def parse_env(path):
    env = {}
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line: continue
        k, v = line.split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
    return env

env = parse_env(os.path.join(B, ".env"))
url = env["OPENAI_API_URL"]; key = env["OPENAI_API_KEY"]
base = url.rsplit("/chat/completions", 1)[0]

print("=" * 80); print("GET /v1/models"); print("=" * 80)
try:
    req = urllib.request.Request(base + "/models", headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.loads(r.read().decode())
    ids = [m.get("id") for m in (d.get("data") or [])]
    print(f"  {len(ids)} models:")
    for i in sorted(ids): print("   ", i)
except urllib.error.HTTPError as e:
    print(f"  HTTP {e.code}: {e.read().decode('utf-8','ignore')[:400]}")
except Exception as e:
    print(f"  {type(e).__name__}: {e}")

print()
print("=" * 80); print("MODEL AVAILABILITY (agent-side models from ms-agent YAMLs)"); print("=" * 80)
def probe(model):
    body = {"model": model, "messages": [{"role": "user", "content": "say pong"}], "max_completion_tokens": 16}
    req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            d = json.loads(r.read().decode())
        txt = (((d.get("choices") or [{}])[0].get("message") or {}).get("content") or "")[:40]
        print(f"  [OK  ] {model:26s} -> {txt!r} usage={ (d.get('usage') or {}).get('total_tokens') }")
    except urllib.error.HTTPError as e:
        print(f"  [FAIL] {model:26s} http={e.code} {e.read().decode('utf-8','ignore')[:160]}")
    except Exception as e:
        print(f"  [ERR ] {model:26s} {type(e).__name__}: {str(e)[:120]}")

for m in ["gpt-5.6-terra", "qwen3.8-flash", "qwen3.8-plus", "gpt-5.2-2025-12-11", "qwen3.5-plus", "gpt-5.5"]:
    probe(m)

print()
print("=" * 80); print("AGENT RUN WALL-CLOCK (report file mtimes)"); print("=" * 80)
for label, d in (("baseline reports", os.path.join(B, "report_baseline", "ms_deepresearch_v2_baseline")),
                 ("p0 reports", os.path.join(B, "report", "ms_deepresearch_v2_p0_v2_20")),
                 ("report/_backup/ms_deepresearch_v2", os.path.join(B, "report", "_backup", "ms_deepresearch_v2"))):
    fs = glob.glob(os.path.join(d, "idx-*.md")) or glob.glob(os.path.join(d, "**", "idx-*.md"), recursive=True)
    if not fs:
        print(f"\n{label}: no files at {d}"); continue
    ts = sorted(os.path.getmtime(f) for f in fs)
    f0 = datetime.datetime.fromtimestamp(ts[0]); f1 = datetime.datetime.fromtimestamp(ts[-1])
    print(f"\n{label}: n={len(fs)}")
    print(f"  first={f0}  last={f1}  span={(f1-f0)}")
    byhour = collections.Counter(datetime.datetime.fromtimestamp(t).strftime("%m-%d %H") for t in ts)
    print("  per-hour counts:", dict(sorted(byhour.items())))

print()
print("=" * 80); print("report/_backup CONTENTS (per-experiment dirs)"); print("=" * 80)
bd = os.path.join(B, "report", "_backup")
for name in sorted(os.listdir(bd)):
    p = os.path.join(bd, name)
    n = len(glob.glob(os.path.join(p, "idx-*"))
            ) if os.path.isdir(p) else 0
    ts = [os.path.getmtime(f) for f in glob.glob(os.path.join(p, "idx-*"))] if os.path.isdir(p) else []
    span = ""
    if ts:
        span = f"  {datetime.datetime.fromtimestamp(min(ts))} .. {datetime.datetime.fromtimestamp(max(ts))}"
    print(f"   {name:34s} files={n:4d}{span}")
