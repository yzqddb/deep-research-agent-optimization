"""Probe whether the GPT relay endpoint and the agent models are still reachable.
Prints NO secrets: only presence/length of keys and HTTP status."""
import os, json, urllib.request, urllib.error, sys

B = r"<HOST_WORKSPACE>\DeepResearch Bench II\DeepResearch-Bench-II"
MS = r"<HOST_WORKSPACE>\ms-agent\ms-agent"

def parse_env(path):
    env = {}
    if not os.path.exists(path):
        return env
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env

bench_env = parse_env(os.path.join(B, ".env"))
ms_env = parse_env(os.path.join(MS, ".env"))

print("=" * 80)
print("KEY PRESENCE")
print("=" * 80)
for label, env in (("bench/.env", bench_env), ("ms-agent/.env", ms_env)):
    print(f"\n[{label}]  ({len(env)} vars)")
    for k in sorted(env):
        v = env[k]
        secretish = any(s in k.upper() for s in ("KEY", "TOKEN", "SECRET", "PASSWORD"))
        shown = f"<len={len(v)}, tail=...{v[-4:]}>" if (secretish and len(v) > 4) else (v[:78] + ("..." if len(v) > 78 else ""))
        print(f"   {k} = {shown}")

print("\n" + "=" * 80)
print("LIVENESS PROBE: /chat/completions")
print("=" * 80)

def probe(url, key, model, label, max_tokens=24):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": "Reply with the single word: pong"}],
        "max_completion_tokens": max_tokens,
    }
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read().decode())
        ch = (data.get("choices") or [{}])[0]
        txt = ((ch.get("message") or {}).get("content") or "")[:60].replace("\n", " ")
        usage = data.get("usage") or {}
        print(f"  [OK  ] {label:34s} model={model:22s} http=200 text={txt!r} usage={usage.get('total_tokens')}")
        return True
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")[:300]
        print(f"  [FAIL] {label:34s} model={model:22s} http={e.code} body={raw}")
        return False
    except Exception as e:
        print(f"  [ERR ] {label:34s} model={model:22s} {type(e).__name__}: {str(e)[:200]}")
        return False

url = bench_env.get("OPENAI_API_URL", "https://api.openai.com/v1/chat/completions")
key = bench_env.get("OPENAI_API_KEY", "")
print(f"  endpoint: {url}")
print(f"  key present: {bool(key)}")
if key:
    probe(url, key, bench_env.get("OPENAI_MODEL", "gpt-5.6-terra"), "judge (bench OPENAI_MODEL)")
    for m in ("gpt-5.6-terra", "gpt-5.5"):
        probe(url, key, m, f"judge alt {m}")
