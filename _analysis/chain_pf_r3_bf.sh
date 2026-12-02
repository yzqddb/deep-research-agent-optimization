#!/usr/bin/env bash
# chain_pf_r3_bf.sh -- run the remaining arms back to back on K2, unattended.
# Order: pf (authorization fix, pre-registered) -> r3 (name-complete querying) -> bf (truncation
# ablation, only if still funded). Each arm must finish before the next writes the key file.
#
# Why: K2 is the only key with room for more than one round, and two arms must never share a key
# at the same time (the burn would be unattributable). This script waits for the r2b round to
# finish, then runs `pf` (12 tasks, matched with r1b/r2b) and then `bf` (8 tasks), writing the key
# file only once the previous runner has actually exited and checking the balance first so a
# half-funded round never starts.
#
# It never touches K0/K1 and never starts an arm whose round already has rows.
set -uo pipefail
B=<HOST_WORKSPACE>
PY=$B/ms-agent/venv/bin/python
LOG=$B/_analysis/chain.log
: > "$LOG"
exec >> "$LOG" 2>&1

say() { printf '[chain %s] %s\n' "$(date +%H:%M:%S)" "$*"; }

alive() {   # $1 = repo dir of the arm
  local p
  for p in $(pgrep -f 'dr_bench_runner[.]py' 2>/dev/null); do
    [ "$(readlink /proc/$p/cwd 2>/dev/null)" = "$1" ] && return 0
  done
  return 1
}

remaining() {   # $1 = key
  set -a; . $B/ms-agent/ms-agent/.env; set +a
  curl -s -H "Authorization: Bearer $1" "$TAVILY_BASE_URL/api/proxy/usage" \
    | $PY -c 'import sys,json;print(json.load(sys.stdin).get("data",{}).get("remaining",-1))' 2>/dev/null
}

rows() {   # $1 = model name
  local f=$B/ms-agent/ms-agent/eval/dr_bench/results/raw_data/$1.jsonl
  [ -f "$f" ] && cat "$f" | wc -l || echo 0
}

# ---- 1. wait for r2b --------------------------------------------------------
say "waiting for the r2b runner (cwd $B/ms-agent-r2) to exit"
while alive "$B/ms-agent-r2"; do sleep 60; done
say "r2b stopped; rows=$(rows ms_deepresearch_v2_r2b)"
K2=$(cat $B/ms-agent-r2/.tavily_key)
say "K2 = ${K2:0:12}… remaining=$(remaining "$K2")"

# ---- 2. arm pf (12 tasks) ---------------------------------------------------
if [ "$(rows ms_deepresearch_v2_pf)" -gt 0 ]; then
  say "pf already has rows -- skipping"
else
  REM=$(remaining "$K2")
  if [ "${REM:-0}" -lt 1900 ]; then
    say "ABORT pf: K2 remaining=$REM < 1900 needed for a 12-task round. Nothing launched."
    exit 0
  fi
  printf '%s\n' "$K2" > $B/ms-agent-pf/.tavily_key
  say "launching pf limit=12 workers=3 (K2 remaining=$REM)"
  bash $B/_analysis/launch_round.sh pf 12 3
  sleep 20
  PF_PID=$(pgrep -f 'dr_bench_runner[.]py' | while read -r p; do
             [ "$(readlink /proc/$p/cwd 2>/dev/null)" = "$B/ms-agent-pf" ] && echo "$p"; done | head -1)
  say "pf runner pid=$PF_PID"
  [ -n "$PF_PID" ] && bash $B/_analysis/watch_arm.sh pf $B/_pilot/pf_round_limit12.log "$PF_PID"
  while alive "$B/ms-agent-pf"; do sleep 60; done
  say "pf stopped; rows=$(rows ms_deepresearch_v2_pf) remaining=$(remaining "$K2")"
fi

# ---- 3. arm r3 (12 tasks) ---------------------------------------------------
# r3 = r2 + the name-complete querying patch (the only arm that attacks the
# "never asked for" bucket: 0 of 1887 missing names had ever appeared in a query).
if [ "$(rows ms_deepresearch_v2_r3)" -gt 0 ]; then
  say "r3 already has rows -- skipping"
else
  REM=$(remaining "$K2")
  if [ "${REM:-0}" -lt 1900 ]; then
    say "ABORT r3: K2 remaining=$REM < 1900 needed for a 12-task round. Falling through to bf."
  else
    printf '%s\n' "$K2" > $B/ms-agent-r3/.tavily_key
    say "launching r3 limit=12 workers=3 (K2 remaining=$REM)"
    bash $B/_analysis/launch_round.sh r3 12 3
    sleep 20
    R3_PID=$(pgrep -f 'dr_bench_runner[.]py' | while read -r p; do
               [ "$(readlink /proc/$p/cwd 2>/dev/null)" = "$B/ms-agent-r3" ] && echo "$p"; done | head -1)
    say "r3 runner pid=$R3_PID"
    [ -n "$R3_PID" ] && bash $B/_analysis/watch_arm.sh r3 $B/_pilot/r3_round_limit12.log "$R3_PID"
    while alive "$B/ms-agent-r3"; do sleep 60; done
    say "r3 stopped; rows=$(rows ms_deepresearch_v2_r3) remaining=$(remaining "$K2")"
  fi
fi

# ---- 4. arm bf (8 tasks) ----------------------------------------------------
if [ "$(rows ms_deepresearch_v2_bf)" -gt 0 ]; then
  say "bf already has rows -- skipping"
  say "done"
  exit 0
fi
REM=$(remaining "$K2")
if [ "${REM:-0}" -lt 1300 ]; then
  say "ABORT bf: K2 remaining=$REM < 1300 needed for an 8-task round. Nothing launched."
  say "done"
  exit 0
fi
printf '%s\n' "$K2" > $B/ms-agent-bf/.tavily_key
say "launching bf limit=8 workers=3 (K2 remaining=$REM)"
bash $B/_analysis/launch_round.sh bf 8 3
sleep 20
BF_PID=$(pgrep -f 'dr_bench_runner[.]py' | while read -r p; do
           [ "$(readlink /proc/$p/cwd 2>/dev/null)" = "$B/ms-agent-bf" ] && echo "$p"; done | head -1)
say "bf runner pid=$BF_PID"
[ -n "$BF_PID" ] && bash $B/_analysis/watch_arm.sh bf $B/_pilot/bf_round_limit8.log "$BF_PID"
while alive "$B/ms-agent-bf"; do sleep 60; done
say "bf stopped; rows=$(rows ms_deepresearch_v2_bf) remaining=$(remaining "$K2")"
say "done"
