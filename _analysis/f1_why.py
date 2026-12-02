#!/usr/bin/env python
"""Why F1 failed: two checks on the instrument and on the ledger.

Check A - instrument contamination.  ``build_assertion_worklist`` emits
``'<n>. [note_xxxxxx.md] <claim>'``.  The r8 assertion test takes the numeric
tokens of the WHOLE line, so the note-file id's digits enter the requirement and
a claim can only count as asserted when the report also contains those digits.
This script recomputes the rate with the ``[note_...]`` prefix stripped.

Check B - is the ledger a compliance record?  The ledger's leading number is the
WRITER's own sequence (1..N, restarting per batch), not the worklist item id, so
it cannot be mapped back to the list.  What can be checked is whether the
sentence the writer says it stated (text after ``::``) is actually in the report.

Usage: "$B/ms-agent/venv/bin/python" _analysis/f1_why.py
Writes: _analysis/results/f1_why.json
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
OUT = os.path.join(B, "_analysis", "results", "f1_why.json")

NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
NAME = re.compile(r"^\[note_[^\]]+\]\s*")
LEDGER = re.compile(r"^\s*\d+\.\s+(STATED|OMITTED)\b[^\n]*")


def load_report_tool(tree: str):
    path = os.path.join(B, tree, "projects", "deep_research", "v2", "tools", "report_tool.py")
    name = "w_" + tree.replace("-", "_")
    pkg = types.ModuleType(name)
    pkg.__path__ = [os.path.dirname(path)]
    sys.modules[name] = pkg
    spec = importlib.util.spec_from_file_location(name + ".report_tool", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def claim_lines(wl):
    return [re.sub(r"^\d+\.\s*", "", ln).strip()
            for ln in wl.splitlines() if re.match(r"^\d+\.\s", ln)]


def num_tokens(text):
    return set(NUM.findall(text))


def normalize(text):
    return " ".join(text.split())


def main() -> int:
    rt = load_report_tool("ms-agent-r10")
    rows = []
    for arm in ARMS:
        for task in TASKS:
            wd = os.path.join(F1, arm, task)
            notes = os.path.join(wd, "evidence", "notes")
            rep_path = os.path.join(wd, "final_report.md")
            if not (os.path.isdir(notes) and os.path.exists(rep_path)):
                continue
            worklist = rt.build_assertion_worklist(notes)
            clauses = claim_lines(worklist)
            report = normalize(open(rep_path, encoding="utf-8", errors="ignore").read())
            reported = num_tokens(report)

            raw_num = raw_as = strip_num = strip_as = 0
            for c in clauses:
                if not num_tokens(c):
                    continue
                raw_num += 1
                if num_tokens(c) <= reported:
                    raw_as += 1
                body = NAME.sub("", c)
                if not num_tokens(body):
                    continue
                strip_num += 1
                if num_tokens(body) <= reported:
                    strip_as += 1

            row = {"arm": arm, "task": task, "claims": len(clauses),
                   "raw_numeric": raw_num, "raw_asserted": raw_as,
                   "stripped_numeric": strip_num, "stripped_asserted": strip_as,
                   "raw_rate": round(100.0 * raw_as / raw_num, 1) if raw_num else None,
                   "stripped_rate": round(100.0 * strip_as / strip_num, 1) if strip_num else None}

            if arm == "r11":
                led_path = os.path.join(wd, "assertion_ledger.md")
                if os.path.exists(led_path):
                    lines = [ln for ln in open(led_path, encoding="utf-8",
                                               errors="ignore").read().splitlines()
                             if LEDGER.match(ln)]
                    stated = [ln for ln in lines if " STATED " in ln.upper().replace("STATED", " STATED ")]
                    stated = [ln for ln in lines if re.search(r"\.\s+STATED\b", ln)]
                    exact = prefix = with_num = 0
                    for ln in stated:
                        sent = normalize(ln.split("::", 1)[1]) if "::" in ln else ""
                        if not sent:
                            continue
                        if sent in report:
                            exact += 1
                        elif sent[:50] and sent[:50] in report:
                            prefix += 1
                        toks = num_tokens(sent)
                        if toks and toks <= reported:
                            with_num += 1
                    row["ledger_lines"] = len(lines)
                    row["ledger_stated"] = len(stated)
                    row["ledger_sentence_exact_in_report"] = exact
                    row["ledger_sentence_prefix_in_report"] = prefix
                    row["ledger_sentence_any_in_report"] = exact + prefix
                    row["ledger_sentence_numbers_in_report"] = with_num
            rows.append(row)

    def pooled(arm, key_n, key_a):
        n = sum(r.get(key_n, 0) for r in rows if r["arm"] == arm)
        a = sum(r.get(key_a, 0) for r in rows if r["arm"] == arm)
        return n, a, (round(100.0 * a / n, 1) if n else None)

    rn, ra, rr = pooled("r10", "raw_numeric", "raw_asserted")
    tn, ta, tr = pooled("r11", "raw_numeric", "raw_asserted")
    rsn, rsa, rsr = pooled("r10", "stripped_numeric", "stripped_asserted")
    tsn, tsa, tsr = pooled("r11", "stripped_numeric", "stripped_asserted")
    led = [r for r in rows if r["arm"] == "r11" and "ledger_lines" in r]
    summary = {
        "raw": {"r10": rr, "r11": tr,
                "r10_n": rn, "r10_a": ra, "r11_n": tn, "r11_a": ta},
        "stripped": {"r10": rsr, "r11": tsr,
                     "r10_n": rsn, "r10_a": rsa, "r11_n": tsn, "r11_a": tsa},
        "ledger_lines_total": sum(r["ledger_lines"] for r in led),
        "ledger_stated_total": sum(r["ledger_stated"] for r in led),
        "ledger_sentence_any_in_report_total": sum(r["ledger_sentence_any_in_report"] for r in led),
        "ledger_sentence_exact_total": sum(r["ledger_sentence_exact_in_report"] for r in led),
        "ledger_sentence_numbers_in_report_total": sum(
            r["ledger_sentence_numbers_in_report"] for r in led),
    }
    payload = {
        "experiment": "Why F1 was null: instrument contamination and what the ledger really records",
        "check_a": ("The worklist line carries a [note_xxxxxx.md] prefix whose digits entered the "
                    "r8 assertion test; 'stripped' recomputes the rate without that prefix."),
        "check_b": ("The ledger's leading number is the writer's own sequence (it restarts per "
                    "batch), so it cannot be mapped to worklist items. What is checkable is whether "
                    "the sentence the writer claims it stated is in the report."),
        "summary": summary,
        "rows": rows,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print()
    print("%-8s %-4s %6s %6s %8s %8s %6s %6s %6s" % (
        "task", "arm", "raw%", "strp%", "ledger", "stated", "exact", "prefix", "nums"))
    for r in rows:
        print("%-8s %-4s %6s %6s %8s %8s %6s %6s %6s" % (
            r["task"], r["arm"], r["raw_rate"], r["stripped_rate"],
            r.get("ledger_lines", "-"), r.get("ledger_stated", "-"),
            r.get("ledger_sentence_exact_in_report", "-"),
            r.get("ledger_sentence_prefix_in_report", "-"),
            r.get("ledger_sentence_numbers_in_report", "-")))
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
