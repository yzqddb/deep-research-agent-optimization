#!/usr/bin/env bash
# One line a minute for a live arm: completed rows, the remaining credits on the key
# the arm is ACTUALLY using (read from its .tavily_key, so the number follows a
# rotation), and whether the runner is still alive.
#
# Why rows come from the raw jsonl: the runner's banner says "Will run N tasks" and
# writes one row per finished task, so `wc -l` is the arm's progress counter.  Burn
# per task = delta(key_rem) / delta(rows), which is how the next rotation is timed.
#
#   meter_arm.sh <arm> <raw_jsonl> <key_file> [minutes]
#   setsid nohup bash _analysis/meter_arm.sh r7 <raw> <keyfile> 1440 >> _pilot/r7_meter.out 2>&1 &
set -u
B=<HOST_WORKSPACE>
ARM=${1:?usage: meter_arm.sh <arm> <raw_jsonl> <key_file> [minutes]}
RAW=${2:?}
KEYF=${3:?}
MIN=${4:-1440}
DIRE=$(dirname "$KEYF")
BU=$(grep -E '^TAVILY_BASE_URL=' "$DIRE/.env" | cut -d= -f2- | tr -d '\r')
OUT="$B/_pilot/${ARM}_meter.log"
printf '%s meter start arm=%s raw=%s\n' "$(date +%H:%M:%S)" "$ARM" "$(basename "$RAW")" >> "$OUT"
for _ in $(seq 1 "$MIN"); do
  K=$(cat "$KEYF" 2>/dev/null)
  REM=$(curl -s --max-time 20 "$BU/api/proxy/usage" -H "Authorization: Bearer $K" \
        | grep -o '"remaining":[0-9]*' | head -1 | cut -d: -f2)
  printf '%s rows=%s key_rem=%s alive=%s\n' "$(date +%H:%M:%S)" \
    "$(wc -l < "$RAW" 2>/dev/null || echo 0)" "${REM:-NA}" \
    "$(pgrep -c -f 'dr_bench_runner[.]py' 2>/dev/null || echo 0)" >> "$OUT"
  sleep 60
done
