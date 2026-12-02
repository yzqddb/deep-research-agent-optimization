#!/usr/bin/env bash
# chain_r4.sh -- after the running chain (chain_pf_r3_bf.sh) finishes, run the r4 arm if budget allows.
# Safe to run concurrently: it only reads the other chain's state and never edits it.
set -uo pipefail
B=<HOST_WORKSPACE>
LOG=$B/_analysis/chain_r4.log
exec >>"$LOG" 2>&1
echo "[chain_r4 $(date +%H:%M:%S)] pid $$ waiting for chain_pf_r3_bf.sh to exit"
while pgrep -f 'chain_pf_r3_bf[.]sh' >/dev/null 2>&1; do sleep 60; done
while pgrep -f 'dr_bench_runner[.]py' >/dev/null 2>&1; do sleep 60; done
KEYFILE=$B/ms-agent-r2/.tavily_key
[ -s "$KEYFILE" ] || { echo "[chain_r4 $(date +%H:%M:%S)] no key file -> ABORT"; exit 3; }
KEY=$(cat "$KEYFILE")
REM=$(curl -s -H "Authorization: Bearer $KEY" "https://tavily.sharyuke.com/api/proxy/usage" \
        | sed -n 's/.*"remaining":[ ]*\([0-9][0-9.]*\).*/\1/p' | head -1)
echo "[chain_r4 $(date +%H:%M:%S)] remaining=$REM  (r4 needs >=1500)"
if [ -z "${REM:-}" ] || [ "${REM%.*}" -lt 1500 ]; then
  echo "[chain_r4 $(date +%H:%M:%S)] ABORT: insufficient budget for r4; nothing launched"
  exit 0
fi
printf '%s\n' "$KEY" > "$B/ms-agent-r4/.tavily_key"
bash "$B/_analysis/launch_round.sh" r4 12 3
echo "[chain_r4 $(date +%H:%M:%S)] r4 launched"
