#!/usr/bin/env bash
# Round meter: one line a minute with every arm's row count and the credits left on
# the key each live arm is actually using (read from its .tavily_key).
# Used to size rounds: burn per task = delta(credits)/delta(rows).
#
#   r1/r2    = pre-bundle-fix arms (kept for the R1-pre reference point)
#   r1b/r2b  = post-bundle-fix arms (checklist actually reaches the reporter)
B=<HOST_WORKSPACE>
R=$B/ms-agent/ms-agent; WT=$B/ms-agent-r2
set -a; . $R/.env; set +a
RAW=$R/eval/dr_bench/results/raw_data
rows() { cat "$1" 2>/dev/null | wc -l; }
K1=$(cat $R/.tavily_key 2>/dev/null)
K2=$(cat $WT/.tavily_key 2>/dev/null)
rem() { curl -s "$TAVILY_BASE_URL/api/proxy/usage" -H "Authorization: Bearer $1" \
        | sed -E 's/.*"remaining":([0-9]+).*/\1/'; }
for i in $(seq 1 480); do
  printf '%s r1rows=%s r2rows=%s r1brows=%s r2brows=%s k1=%s k2=%s\n' \
    "$(date +%H:%M:%S)" \
    "$(rows $RAW/ms_deepresearch_v2_r1.jsonl)" "$(rows $RAW/ms_deepresearch_v2_r2.jsonl)" \
    "$(rows $RAW/ms_deepresearch_v2_r1b.jsonl)" "$(rows $RAW/ms_deepresearch_v2_r2b.jsonl)" \
    "$(rem "$K1")" "$(rem "$K2")"
  sleep 60
done
