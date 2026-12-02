#!/usr/bin/env bash
# Sample per-key tavily credit balances + R1 row count once a minute, so the real
# burn rate (credits/task) can be derived instead of guessed.
B=<HOST_WORKSPACE>
R=$B/ms-agent/ms-agent
RAW=$R/eval/dr_bench/results/raw_data/ms_deepresearch_v2_r1.jsonl
set -a; . $R/.env; set +a
K0=$(grep -E '^TAVILY_API_KEY=' $R/.env | head -1 | cut -d= -f2)
K1=$(sed -n '60p' $R/.env | sed -E 's/^#\s*TAVILY_API_KEY=//')
K2=$(sed -n '61p' $R/.env | sed -E 's/^#\s*TAVILY_API_KEY=//')
rem() { curl -s "$TAVILY_BASE_URL/api/proxy/usage" -H "Authorization: Bearer $1" \
        | sed -E 's/.*"remaining":([0-9]+).*/\1/'; }
for i in $(seq 1 40); do
  rows=$(wc -l < $RAW 2>/dev/null || echo 0)
  printf '%s rows=%s k0=%s k1=%s k2=%s\n' "$(date +%H:%M:%S)" "$rows" "$(rem $K0)" "$(rem $K1)" "$(rem $K2)"
  sleep 60
done
