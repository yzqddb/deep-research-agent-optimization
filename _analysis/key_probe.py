#!/usr/bin/env python3
"""Prove that a checkout now resolves its Tavily key from `<repo>/.tavily_key`,
and that the key actually works against the proxy.

    PYTHONPATH=<repo> <venv>/bin/python _analysis/key_probe.py --repo <repo>

Prints the resolution source, a masked key, and the result of one live search
(1 search = 2 Tavily credits), so it doubles as a smoke test of a newly written
key file.  Run it with `--no-search` to check resolution only.
"""
from __future__ import annotations

import argparse
import os
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--no-search', action='store_true')
    ap.add_argument('--query', default='DeepResearch Bench II benchmark')
    args = ap.parse_args()

    repo = os.path.abspath(args.repo)
    if repo not in sys.path:
        sys.path.insert(0, repo)

    from ms_agent.tools.search.tavily.search import (
        _TAVILY_KEY_FILE, TavilySearch, resolve_tavily_api_key)
    from ms_agent.tools.search.tavily.schema import TavilySearchRequest

    print(f'repo            : {repo}')
    print(f'key file        : {_TAVILY_KEY_FILE}')
    print(f'key file exists : {os.path.exists(_TAVILY_KEY_FILE)}')

    key = resolve_tavily_api_key()
    src = 'unknown'
    if os.path.exists(_TAVILY_KEY_FILE):
        with open(_TAVILY_KEY_FILE, 'r', encoding='utf-8') as fh:
            if fh.read().strip() == key:
                src = '<repo>/.tavily_key'
    if src == 'unknown' and os.getenv('TAVILY_API_KEY') == key:
        src = '$TAVILY_API_KEY (env)'
    masked = f'{key[:8]}…{key[-4:]}' if len(key) > 14 else '(empty)'
    print(f'resolved key    : {masked}  from {src}')

    if args.no_search:
        return 0 if key else 1

    client = TavilySearch()
    print(f'client key      : {client._api_key[:8]}…{client._api_key[-4:]}')
    req = TavilySearchRequest(query=args.query, max_results=1)
    try:
        res = client.search(req)
    except Exception as exc:  # noqa: BLE001 - probe reports the raw failure
        print(f'search FAILED   : {type(exc).__name__}: {exc}')
        return 2
    results = getattr(res, 'results', None) or []
    print(f'search OK       : {len(results)} result(s)')
    for item in results[:2]:
        url = getattr(item, 'url', None) or (item.get('url') if isinstance(item, dict) else '?')
        print(f'  - {url}')
    usage = getattr(res, 'usage', None) or getattr(res, 'tavily_usage', None)
    if usage:
        print(f'usage           : {usage}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
