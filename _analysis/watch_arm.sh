#!/usr/bin/env bash
# Start exactly one credit fuse for an arm.
#
# Why this exists: `key_watch.sh` is the only thing that stops a runner when the
# search key dies, and it is easy to end up with either zero or several copies of
# it (both observed on 2026-11-19). Duplicates race to kill the same runner; zero
# copies means a dead key quietly keeps writing evidence-free rows into the arm.
#
# Why detection uses the argument vector and not a command-line substring:
# `pgrep -af 'key_watch'` matches the shell that is running the pgrep, because that
# shell's command line quotes the pattern (or a log name). A character class
# ('key_wat[c]h') fixes only the pattern matching itself -- it does NOT help when
# the invoking command line mentions the literal string somewhere else (a grep
# argument, a log path). Observed failure:
#     [info] killing existing watchdog(s): 686483      <- the caller's own shell
#     [exit code: 15]
# so identify watchdogs by where the name sits in argv:
#   ps -eo pid,ppid,args => $1=pid $2=ppid $3=bash $4=/path/to/key_watch.sh $5=log ...
#
# One watchdog is TWO processes: `key_watch.sh` itself plus the subshell of its
# `tail -F | while read` pipeline. Both carry an identical argv, so a naive count
# reports 2 per watchdog (that is where the phantom "four watchdogs" came from) and
# killing the subshell alone silently ends the watchdog (the loop is the subshell;
# `tail` then dies on SIGPIPE). Dedupe therefore kills every matching pid, while
# the liveness count keeps only pids whose parent is not itself a watchdog.
#
# Usage: watch_arm.sh <arm> <log> <runner_pid>
set -u
ARM="${1:?usage: watch_arm.sh <arm> <log> <runner_pid>}"
LOG="${2:?usage: watch_arm.sh <arm> <log> <runner_pid>}"
RUNNER="${3:?usage: watch_arm.sh <arm> <log> <runner_pid>}"

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
# key_watch.sh lives in _pilot/, this launcher in _analysis/ -- mixing them up
# produced `bash: .../_analysis/key_watch.sh: No such file or directory` in the
# watchdog log while exit code stayed 5 (dead fuse, no error surface).
WATCH="$ROOT/_pilot/key_watch.sh"
MARKER="$ROOT/_pilot/key_watch_${ARM}.fired"

# Scope every match to THIS arm's runner pid, otherwise the two arms' fuses kill
# each other: on 2026-11-19 18:03 launching r2b's fuse terminated r1b's (the match
# was arm-blind), and r1b then sat with a dead key fuse -- the exact failure this
# script exists to prevent. argv is `bash <key_watch.sh> <LOG> <RUNNER> <MARKER>`,
# so $6 is the runner pid and is unique per arm.
all_matching_pids() {
  ps -eo pid,ppid,args | awk -v r="$RUNNER" '$4 ~ /key_watch\.sh$/ && $6 == r { print $1 }'
}

count_watchdogs() {
  ps -eo pid,ppid,args | awk -v r="$RUNNER" '
    $4 ~ /key_watch\.sh$/ && $6 == r { pid[n]=$1; par[n]=$2; member[$1]=1; n++ }
    END { c=0; for (i=0;i<n;i++) if (!(par[i] in member)) c++; print c }'
}

[ -f "$LOG" ] || { echo "[abort] log not found: $LOG"; exit 3; }
[ -f "$WATCH" ] || { echo "[abort] watchdog script not found: $WATCH"; exit 6; }
kill -0 "$RUNNER" 2>/dev/null || { echo "[abort] runner $RUNNER is not alive"; exit 4; }

existing=$(all_matching_pids)
if [ -n "$existing" ]; then
  echo "[info] killing existing watchdog process(es): $(echo $existing | tr '\n' ' ')"
  kill -TERM $existing 2>/dev/null || true
  sleep 1
fi

rm -f "$MARKER"
setsid nohup bash "$WATCH" "$LOG" "$RUNNER" "$MARKER" \
  > "$HERE/key_watch_${ARM}.log" 2>&1 < /dev/null &
sleep 2
alive=$(count_watchdogs)
echo "[ok] watchdogs alive now: $alive  (arm=$ARM runner=$RUNNER marker=$MARKER)"
[ "$alive" -eq 1 ] || { echo "[warn] expected exactly 1 watchdog, found $alive"; exit 5; }
