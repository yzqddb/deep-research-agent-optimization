"""Shared reach/coverage helpers for the offline pre-flight instruments.

Candidate 4b of the S3 follow-up: the S3 pre-flight (`s3_appendix_preflight.py`)
proved the value of measuring a mechanism's REACH before pricing an arm, so the
pieces every such pre-flight needs live here instead of being copy-pasted:

  * the two presence tests - the ledger's own lenient any-token test, and a
    STRICT paired-context test that brackets it from the other side;
  * per-file body/note selection (with provenance), mirroring
    `rubric_loss_ledger.py`'s traversal rule;
  * the power helper (MDD80) and the two pre-registered constants.

PRESENCE SEMANTICS (the point of this module)
---------------------------------------------
`rubric_loss_ledger.py` decides "did the agent hold this value?" with
`present(tokens, text)` = ANY distinctive token of the criterion appears
anywhere in the text.  That is deliberately generous (absence is strong
evidence, presence is weak), which means every loss share it reports is a
LOWER bound and every delivery share an UPPER bound.

`strict_present` adds the minimum notion of "stated in context": every numeric
token of the criterion must appear, AND (when the criterion has >= 2 tokens) at
least two of them must be co-located within PAIR_WINDOW characters.  A single
value scattered across the document no longer counts as delivered.

The two tests therefore BRACKET the truth:

    delivery in [strict_present, lenient present]
    loss     in [lenient loss,   strict loss]

Strict is conservative in one direction only: it uses each token's FIRST
occurrence, so a genuine co-occurrence later in the text can be missed, which
can only push the strict share of loss UP (never down).  Criteria with fewer
than two distinctive tokens cannot be paired at all, so strict is vacuous there
and equals the lenient verdict; `ledger_strict_probe.py` counts them so the
reader can see how much of the strict signal is vacuous (it is not).

Neither module modifies `rubric_loss_ledger.py`: its bytes are pinned by
`results/s3_design_v2.json` and by audit §24, so the strict column is computed
in a separate probe.

Usage:  import reach_common as RC  (run from _analysis/, or with it on sys.path)
"""

from __future__ import annotations

import os
import sys
from typing import Dict, Iterable, Optional, Set

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import rubric_loss_ledger as R  # noqa: E402  (single source of token semantics)

B = os.path.dirname(HERE)
BT = os.path.join(B, "DeepResearch Bench II", "DeepResearch-Bench-II")

# The pre-registered decision constants (results/s3_design_v2.json).
FLOOR = 0.023
CEILING = 0.0662
SCORED = 9415          # scored criteria in each 132-task arm's ledger
Z80 = 2.8016           # two-sided 80% power at alpha = 0.05
PAIR_WINDOW = 200      # chars within which two distinctive tokens count as paired


def mdd80(sd: float, n: int) -> float:
    """Minimum detectable difference at 80% power (asset A1)."""
    return Z80 * sd / (n ** 0.5)


def resolve(path: str) -> str:
    """Ledger artifacts record repo-relative paths; resolve them from BT."""
    return path if os.path.isabs(path) else os.path.join(BT, path)


def is_numeric(tok: str) -> bool:
    """A token produced by NUM_RE (raw_tokens strips the thousands commas)."""
    return bool(R.NUM_RE.fullmatch(tok))


def lenient_present(tokens: Set[str], text: str) -> bool:
    """The ledger's own test: ANY distinctive token appears anywhere."""
    return R.present(tokens, text)


def first_positions(tokens: Iterable[str], text: str) -> Dict[str, int]:
    """token -> earliest index of any of its variant spellings (-1 if absent)."""
    pos: Dict[str, int] = {}
    for t in tokens:
        p = -1
        for v in R.variants(t):
            i = text.find(v)
            if i != -1 and (p == -1 or i < p):
                p = i
        pos[t] = p
    return pos


def strict_present(tokens: Set[str], text: str,
                   window: int = PAIR_WINDOW) -> bool:
    """Paired-context presence: all numbers present AND two tokens co-located.

    Vacuous for single-token criteria (nothing to pair), where it degrades to
    the lenient verdict on that one token.
    """
    if not tokens:
        return False
    for t in tokens:
        if is_numeric(t) and not any(v in text for v in R.variants(t)):
            return False
    if len(tokens) < 2:
        return all(any(v in text for v in R.variants(t)) for t in tokens)
    pos = sorted(p for p in first_positions(tokens, text).values() if p != -1)
    for i in range(len(pos) - 1):
        if pos[i + 1] - pos[i] <= window:
            return True
    return False


def presence2(tokens: Set[str], text: str) -> tuple:
    """(lenient, strict) for one text; strict is False whenever lenient is."""
    if not tokens:
        return (False, False)
    lenient = R.present(tokens, text)
    return (lenient, strict_present(tokens, text) if lenient else False)


def layer_of(tokens: Set[str], rep: str, notes: str, bodies: str,
             strict: bool = False) -> str:
    """Deepest level containing the criterion's value (R.LEVELS)."""
    test = strict_present if strict else R.present
    if test(tokens, rep):
        return "report"
    if test(tokens, notes):
        return "notes_only"
    if test(tokens, bodies):
        return "bodies_only"
    return "nowhere"


# --------------------------------------------------------------------------- #
# per-file corpus traversal (provenance-preserving, mirrors R.bodies_of)
# --------------------------------------------------------------------------- #
def body_files(root: str) -> list:
    """Every spilled fetch body under a task workdir, with its source URL.

    Same selection rule as `rubric_loss_ledger.bodies_of` (a path containing
    /bodies/, or a basename starting with search_result_*), but returns the
    individual files so a pre-flight can carry the row's provenance.
    """
    out = []
    web = os.path.join(root, ".ms_agent", "web_search")
    if not os.path.isdir(web):
        return out
    for dirpath, _dirnames, filenames in os.walk(web):
        for name in filenames:
            if not name.endswith(".md"):
                continue
            p = os.path.join(dirpath, name)
            if "/bodies/" not in p and not name.startswith("search_result_"):
                continue
            out.append(p)
    return sorted(out)


def note_files(root: str) -> list:
    """Every evidence note under a task workdir (the writer's own notes)."""
    nd = os.path.join(root, "evidence", "notes")
    if not os.path.isdir(nd):
        return []
    return sorted(os.path.join(nd, n) for n in os.listdir(nd)
                  if n.endswith(".md"))


def body_url(path: str) -> str:
    """The `**URL:** ...` provenance line of a spilled body, else ''."""
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            head = fh.read(4096)
    except OSError:
        return ""
    for line in head.splitlines():
        s = line.strip()
        if s.startswith("**URL:**"):
            return s.split("**URL:**", 1)[1].strip()
    return ""


def load_ledger_arm(label: str) -> dict:
    """Read one frozen `results/rubric_loss_ledger_<label>.json` artifact."""
    import json
    with open(os.path.join(B, "_analysis", "results",
                           f"rubric_loss_ledger_{label}.json"),
              encoding="utf-8") as fh:
        return json.load(fh)


def paired_stats(per_task: Dict[int, Dict[str, float]], other: Dict[int, Dict[str, float]],
                 key: str) -> Optional[dict]:
    """mean/sd/n of one statistic on the paired task ids, with a paired delta."""
    idx = sorted(set(per_task) & set(other))
    if not idx:
        return None
    import statistics
    a = [per_task[i][key] for i in idx]
    b = [other[i][key] for i in idx]
    d = [y - x for x, y in zip(a, b)]
    return {"n": len(idx), "mean": statistics.fmean(a), "sd": statistics.pstdev(a),
            "mean_other": statistics.fmean(b), "sd_other": statistics.pstdev(b),
            "delta_mean": statistics.fmean(d), "delta_sd": statistics.pstdev(d),
            "mdd80_single": mdd80(statistics.pstdev(a), len(idx)),
            "mdd80_paired": mdd80(statistics.pstdev(d), len(idx))}
