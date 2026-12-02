#!/usr/bin/env python
"""F1 offline read-out: control (r10) vs treatment (r11) writer-only replays.

Purpose
-------
F1 tests the one mechanism-matched, untested lever: shrink the writer's live
constraint set per call.  The treatment (ms-agent-r11) hands the reporter the
assertion worklist in batches of 6 (``get_assertion_worklist(count=6, start=N)``)
and demands one ``assertion_ledger.md`` line per item; the control (ms-agent-r10)
is unpatched r7 code.  Both replay the SAME r7 workdirs with no search tools, so
Tavily spend is zero.

This script reads the finished replays and reports, per arm and task:
  * the offline assertion rate (identical instrument to
    ``_analysis/r8_offline_check.py``: a numeric worklist claim counts as
    asserted when ALL of its numeric tokens appear in the report text), so the
    numbers are comparable with the documented r7 baseline of 27.1%;
  * the treatment's own ``assertion_ledger.md`` self-report (STATED / OMITTED);
  * how often the writer actually called the worklist tool.

Usage:  "$B/ms-agent/venv/bin/python" _analysis/f1_replay_check.py
Writes: _analysis/results/f1_replay.json
"""

import importlib.util
import json
import os
import re
import sys
import types

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F1 = os.path.join(B, "_pilot", "f1_replay")
TASKS = ["task7", "task13", "task19", "task47", "task89", "task92"]
ARMS = ["r10", "r11"]
OUT = os.path.join(B, "_analysis", "results", "f1_replay.json")

NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
LEDGER = re.compile(r"^\s*(\d+)\.\s+(STATED|OMITTED)\b")


def load_report_tool(tree: str):
    """Load a tree's report_tool.py as a synthetic package member (relative
    imports inside it need a package context)."""
    path = os.path.join(B, tree, "projects", "deep_research", "v2", "tools", "report_tool.py")
    name = "f1_" + tree.replace("-", "_")
    pkg = types.ModuleType(name)
    pkg.__path__ = [os.path.dirname(path)]
    sys.modules[name] = pkg
    spec = importlib.util.spec_from_file_location(name + ".report_tool", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def claim_lines(worklist: str):
    return [re.sub(r"^\d+\.\s*", "", ln).strip()
            for ln in worklist.splitlines() if re.match(r"^\d+\.\s", ln)]


def num_tokens(text: str):
    return set(NUM.findall(text))


def report_text(wd: str):
    p = os.path.join(wd, "final_report.md")
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return open(p, encoding="utf-8", errors="ignore").read(), "final_report.md"
    rd = os.path.join(wd, "reports")
    if os.path.isdir(rd):
        fs = [os.path.join(rd, f) for f in os.listdir(rd) if f.endswith(".md")]
        if fs:
            p = max(fs, key=os.path.getsize)
            return open(p, encoding="utf-8", errors="ignore").read(), os.path.relpath(p, wd)
    return None, None


def ledger_stats(wd: str):
    p = os.path.join(wd, "assertion_ledger.md")
    if not os.path.exists(p):
        return None
    stated_items, omitted_items = [], []
    for ln in open(p, encoding="utf-8", errors="ignore").read().splitlines():
        m = LEDGER.match(ln)
        if not m:
            continue
        n, kind = int(m.group(1)), m.group(2)
        (stated_items if kind == "STATED" else omitted_items).append(n)
    return {"path": "assertion_ledger.md", "bytes": os.path.getsize(p),
            "distinct_items": len(set(stated_items) | set(omitted_items)),
            "stated": len(stated_items), "omitted": len(omitted_items),
            "stated_items": sorted(set(stated_items)), "omitted_items": sorted(set(omitted_items))}


def tool_calls(wd: str, arm: str, task: str):
    log = os.path.join(F1, "%s.%s.log" % (arm, task))
    if not os.path.exists(log):
        return None
    txt = open(log, encoding="utf-8", errors="ignore").read()
    return {
        "worklist_tool_calls": len(re.findall(r"get_assertion_worklist", txt)),
        "batch_headers": len(re.findall(r"batch \d+-\d+ of \d+", txt)),
        "ledger_mentions": len(re.findall(r"assertion_ledger", txt)),
    }


def main() -> int:
    rt = load_report_tool("ms-agent-r10")   # unpatched builder = common basis
    rows = []
    for arm in ARMS:
        for task in TASKS:
            wd = os.path.join(F1, arm, task)
            notes = os.path.join(wd, "evidence", "notes")
            rep, rep_name = report_text(wd)
            row = {"arm": arm, "task": task, "workdir": wd,
                   "notes": len([f for f in os.listdir(notes)]) if os.path.isdir(notes) else 0,
                   "report": rep_name, "report_chars": len(rep) if rep else 0,
                   "ledger": ledger_stats(wd), "log": tool_calls(wd, arm, task)}
            if os.path.isdir(notes) and rep:
                worklist = rt.build_assertion_worklist(notes)
                reported = num_tokens(rep)
                numeric = asserted = 0
                for claim in claim_lines(worklist):
                    need = num_tokens(claim)
                    if not need:
                        continue
                    numeric += 1
                    if need <= reported:
                        asserted += 1
                row.update({"worklist_items": len(claim_lines(worklist)),
                            "numeric_claims": numeric, "asserted": asserted,
                            "rate": round(100.0 * asserted / numeric, 1) if numeric else None})
                if row.get("ledger"):
                    items = claim_lines(worklist)
                    chk = pres = 0
                    for n in row["ledger"]["stated_items"]:
                        if not (1 <= n <= len(items)):
                            continue
                        need = num_tokens(items[n - 1])
                        if not need:
                            continue
                        chk += 1
                        if need <= reported:
                            pres += 1
                    row["ledger_stated_numeric_checked"] = chk
                    row["ledger_stated_numeric_present"] = pres
            rows.append(row)

    def rate(arm, task):
        for r in rows:
            if r["arm"] == arm and r["task"] == task:
                return r.get("rate")
        return None

    paired = []
    for task in TASKS:
        a, b = rate("r10", task), rate("r11", task)
        paired.append({"task": task, "r10_rate": a, "r11_rate": b,
                       "delta_pp": (round(b - a, 1) if (a is not None and b is not None) else None)})
    dels = [p["delta_pp"] for p in paired if p["delta_pp"] is not None]
    def arm_mean(arm):
        vals = [r["rate"] for r in rows if r["arm"] == arm and r.get("rate") is not None]
        return round(sum(vals) / len(vals), 1) if vals else None
    led = [r for r in rows if r["arm"] == "r11" and r["ledger"]]

    def pooled(arm):
        num = sum(r.get("numeric_claims", 0) for r in rows if r["arm"] == arm)
        ast = sum(r.get("asserted", 0) for r in rows if r["arm"] == arm)
        return num, ast, (round(100.0 * ast / num, 1) if num else None)

    n10, a10, p10 = pooled("r10")
    n11, a11, p11 = pooled("r11")
    led_stated = sum(r["ledger"]["stated"] for r in led)
    led_om = sum(r["ledger"]["omitted"] for r in led)
    led_items = sum(r["ledger"]["distinct_items"] for r in led)
    listed = sum(r.get("worklist_items", 0) for r in rows if r["arm"] == "r11")
    summary = {
        "tasks": TASKS, "arms": ARMS,
        "r10_mean_rate": arm_mean("r10"), "r11_mean_rate": arm_mean("r11"),
        "paired_delta_mean_pp": round(sum(dels) / len(dels), 1) if dels else None,
        "r10_pooled_rate": p10, "r11_pooled_rate": p11,
        "pooled_delta_pp": (round(p11 - p10, 1) if (p10 is not None and p11 is not None) else None),
        "r10_pooled_numeric_claims": n10, "r10_pooled_asserted": a10,
        "r11_pooled_numeric_claims": n11, "r11_pooled_asserted": a11,
        "tasks_with_a_report_both_arms": len(dels),
        "r11_cells_with_a_ledger": len(led),
        "r11_worklist_items_listed": listed,
        "ledger_lines_total": led_stated + led_om,
        "ledger_stated_total": led_stated, "ledger_omitted_total": led_om,
        "ledger_distinct_items": led_items,
        "ledger_coverage_pct_of_listed": (round(100.0 * led_items / listed, 1) if listed else None),
        "ledger_self_report_accuracy": (round(100.0 * a11 / led_stated, 1) if led_stated else None),
        "ledger_stated_numeric_checked": sum(r.get("ledger_stated_numeric_checked", 0) for r in led),
        "ledger_stated_numeric_present": sum(r.get("ledger_stated_numeric_present", 0) for r in led),
        "ledger_stated_present_pct": (round(100.0 * sum(r.get("ledger_stated_numeric_present", 0) for r in led) / sum(r.get("ledger_stated_numeric_checked", 0) for r in led), 1) if sum(r.get("ledger_stated_numeric_checked", 0) for r in led) else None),
        "worklist_calls_r10_total": sum((r.get("log") or {}).get("worklist_tool_calls", 0)
                                        for r in rows if r["arm"] == "r10"),
        "worklist_calls_r11_total": sum((r.get("log") or {}).get("worklist_tool_calls", 0)
                                        for r in rows if r["arm"] == "r11"),
    }
    payload = {
        "experiment": "F1 writer-only replay: batched assertion (r11) vs unpatched r7 (r10)",
        "question": ("Does shrinking the writer's live constraint set per call (<=6 worklist "
                     "items + one ledger line per item) raise the offline assertion rate above "
                     "the r7 baseline of 27.1%?"),
        "method": ("Both arms replay the SAME r7 workdirs (notes already on disk) with "
                   "reporter_only.yaml, no search tools, Tavily spend 0. The assertion rate uses "
                   "the r8 instrument: for every worklist claim carrying numbers, all of its "
                   "numeric tokens must appear in the report text."),
        "baseline_r7_assertion_rate": 27.1,
        "summary": summary, "rows": rows, "paired": paired,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    for p in paired:
        print("  %-8s r10=%s  r11=%s  delta=%s pp" % (p["task"], p["r10_rate"], p["r11_rate"], p["delta_pp"]))
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
