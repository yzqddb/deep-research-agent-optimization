#!/usr/bin/env python3
"""Make the Tavily key rotatable without restarting a running benchmark arm.

Why this exists
---------------
`ms-agent` resolves the Tavily key with `os.getenv('TAVILY_API_KEY')` **at
object construction time** (``tavily/search.py``, ``tavily/fetcher.py``,
``websearch_tool.py``).  A benchmark runner exports `.env` once at launch
(``set -a; source .env``), so editing `.env` cannot reach a runner that is
already up: every searcher sub-agent inherits the launch-time environment.

That costs real money once the Tavily key quota runs out: the only way to switch
keys would be a restart, and a restart re-runs every in-flight task from scratch
(the runner is resume-safe for *finished* tasks only, see
``dr_bench_runner.py::_load_existing_ids``).  With ~6 workers that is ~6 partial
tasks of quota burnt per switch.

The patch
---------
A tiny resolver is added to ``tavily/search.py``::

    resolve_tavily_api_key(api_key=None) -> str

with precedence

    explicit argument  >  $TAVILY_API_KEY_FILE  >  <repo>/.tavily_key  >  $TAVILY_API_KEY

``<repo>/.tavily_key`` is read **per object construction**, i.e. once per
searcher sub-agent process (a fresh ``python -c`` spawn).  Rotating a key is
therefore just ``echo <new-key> > <repo>/.tavily_key`` — the next sub-agent
picks it up, and nothing else changes.  Without the file the behaviour is
byte-for-byte the old behaviour, so this is safe to leave in place.

Usage
-----
    python3 _analysis/apply_keyfile_patch.py --repo <checkout> --check
    python3 _analysis/apply_keyfile_patch.py --repo <checkout> --apply
"""
from __future__ import annotations

import argparse
import ast
import os
import sys

HELPER_ANCHOR = (
    "KEYLESS_HEADER = {'X-Tavily-Access-Mode': 'keyless'}\n")

HELPER = '''
#: Rotatable Tavily key for this checkout.  Read at construction time (once per
#: searcher sub-agent process) so a long-running arm can be moved to a fresh key
#: by writing this file -- no runner restart, no re-running in-flight tasks.
#: Precedence: explicit argument > $TAVILY_API_KEY_FILE > <repo>/.tavily_key >
#: $TAVILY_API_KEY.
_TAVILY_KEY_FILE = os.path.join(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(
                os.path.dirname(
                    os.path.dirname(os.path.abspath(__file__)))))), '.tavily_key')


def resolve_tavily_api_key(api_key: Optional[str] = None) -> str:
    """Return the Tavily key to use, preferring the rotatable key file."""
    if api_key:
        return api_key
    for path in (os.getenv('TAVILY_API_KEY_FILE'), _TAVILY_KEY_FILE):
        if not path:
            continue
        try:
            with open(path, 'r', encoding='utf-8') as fh:
                key = fh.read().strip()
        except OSError:
            continue
        if key:
            return key
    return os.getenv('TAVILY_API_KEY') or ''
'''

OLD_ASSIGN = "        self._api_key = api_key or os.getenv('TAVILY_API_KEY') or ''\n"
NEW_ASSIGN_SEARCH = "        self._api_key = resolve_tavily_api_key(api_key)\n"
NEW_ASSIGN_FETCH = (
    "        from ms_agent.tools.search.tavily.search import \\\n"
    "            resolve_tavily_api_key\n"
    "        self._api_key = resolve_tavily_api_key(api_key)\n")

WS_HELPER_ANCHOR = 'logger = get_logger()\n'
WS_HELPER = '''

def _resolve_tavily_key() -> Optional[str]:
    """Rotatable Tavily key (see ``tavily/search.py::resolve_tavily_api_key``)."""
    from ms_agent.tools.search.tavily.search import resolve_tavily_api_key
    return resolve_tavily_api_key()
'''

WS_CTOR_OLD = ("        return TavilySearch(\n"
               "            api_key=api_key or os.getenv('TAVILY_API_KEY'),\n")
WS_CTOR_NEW = ("        return TavilySearch(\n"
               "            api_key=api_key or _resolve_tavily_key(),\n")

WS_KEYS_OLD = ("            'tavily': (getattr(tool_cfg, 'tavily_api_key', None)\n"
               "                       or os.getenv('TAVILY_API_KEY'))\n"
               "            if tool_cfg else os.getenv('TAVILY_API_KEY'),\n")
WS_KEYS_NEW = ("            'tavily': (getattr(tool_cfg, 'tavily_api_key', None)\n"
               "                       or _resolve_tavily_key())\n"
               "            if tool_cfg else _resolve_tavily_key(),\n")


def patch_file(path: str, edits: list[tuple[str, str, str]], check: bool) -> str:
    """Apply (label, old, new) edits to one file.  Returns a status string."""
    with open(path, 'r', encoding='utf-8') as fh:
        text = fh.read()
    original = text
    for label, old, new in edits:
        if new in text:
            continue  # idempotent: already applied
        count = text.count(old)
        if count != 1:
            return f'FAIL {path}: anchor for {label} found {count} times (need 1)'
        text = text.replace(old, new)
    if text == original:
        return f'ok (already applied) {path}'
    if check:
        return f'would patch {path}'
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)
    return f'patched {path}'


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True, help='ms-agent checkout root')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    if not (args.check or args.apply):
        ap.error('pass --check or --apply')

    repo = os.path.abspath(args.repo)
    targets = {
        os.path.join(repo, 'ms_agent/tools/search/tavily/search.py'): [
            ('helper', HELPER_ANCHOR, HELPER_ANCHOR + HELPER),
            ('assign', OLD_ASSIGN, NEW_ASSIGN_SEARCH),
        ],
        os.path.join(repo, 'ms_agent/tools/search/tavily/fetcher.py'): [
            ('assign', OLD_ASSIGN, NEW_ASSIGN_FETCH),
        ],
        os.path.join(repo, 'ms_agent/tools/search/websearch_tool.py'): [
            ('helper', WS_HELPER_ANCHOR, WS_HELPER_ANCHOR + WS_HELPER),
            ('ctor', WS_CTOR_OLD, WS_CTOR_NEW),
            ('keys', WS_KEYS_OLD, WS_KEYS_NEW),
        ],
    }

    statuses = []
    for path, edits in targets.items():
        if not os.path.exists(path):
            print(f'FAIL missing file: {path}')
            return 2
        status = patch_file(path, edits, check=args.check)
        print(status)
        statuses.append(status)
    if any(s.startswith('FAIL') for s in statuses):
        return 3
    if args.check:
        return 0

    # Hard post-conditions: every marker present, every file parses.
    markers = {
        targets and list(targets)[0]: ['resolve_tavily_api_key', '_TAVILY_KEY_FILE'],
        list(targets)[1]: ['resolve_tavily_api_key'],
        list(targets)[2]: ['_resolve_tavily_key'],
    }
    ok = True
    for path, needles in markers.items():
        with open(path, 'r', encoding='utf-8') as fh:
            text = fh.read()
        for needle in needles:
            if needle not in text:
                print(f'VERIFICATION FAILED: {needle} missing from {path}')
                ok = False
        try:
            ast.parse(text, filename=path)
        except SyntaxError as exc:
            print(f'VERIFICATION FAILED: {path} does not parse: {exc}')
            ok = False
    if not ok:
        print('VERIFICATION FAILED -- the arm must not be launched:')
        return 4
    print(f'verified: {len(markers)} file(s) patched, markers present, all parse.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
