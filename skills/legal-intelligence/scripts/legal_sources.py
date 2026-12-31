#!/usr/bin/env python3
"""Read-only public legal-source clients. No dependencies or embedded credentials."""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request

OLDP = "https://de.openlegaldata.io/mcp"
CELLAR = "https://publications.europa.eu/webapi/rdf/sparql"
READ_TOOLS = {
    "get_server_instructions", "get_court", "list_courts", "filter_cases",
    "get_case", "get_case_statistics", "get_similar_cases", "search_cases",
    "get_law_section", "list_law_books", "search_laws", "get_case_references",
    "get_cases_for_law", "get_citing_cases", "validate_citation",
    "get_platform_info", "search_legal", "whoami",
}
MAX_BYTES = 2_000_000

def get_json(request):
    with urllib.request.urlopen(request, timeout=30) as reply:
        raw = reply.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("Response exceeds bounded retrieval size; narrow the query.")
        return json.loads(raw.decode("utf-8"))

def call_oldp(method, params=None):
    if method not in {"tools/list", "tools/call"}:
        raise ValueError("Only read-only discovery/retrieval is supported.")
    if method == "tools/call" and (not isinstance(params, dict) or params.get("name") not in READ_TOOLS):
        raise ValueError("Unsupported or non-read-only tool.")
    request = urllib.request.Request(
        OLDP,
        data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                         "params": params or {}}).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream",
                 "MCP-Protocol-Version": "2025-03-26",
                 "User-Agent": "German-Legal-OSINT/0.1"},
        method="POST",
    )
    result = get_json(request)
    if "error" in result or result.get("result", {}).get("isError"):
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    return result

def call_cellar(query):
    # This utility is intentionally limited to bounded SELECT and ASK queries.
    # Prohibit update and federated queries even when the public backend would reject them.
    if re.search(r"\b(UPDATE|DELETE|INSERT|LOAD|CLEAR|DROP|CREATE|MOVE|COPY|ADD|SERVICE|WITH)\b", query, re.I):
        raise ValueError("Only non-federated SELECT/ASK reads are supported.")
    if not re.search(r"\b(SELECT|ASK)\b", query, re.I):
        raise ValueError("A SELECT or ASK query is required.")
    limits = re.findall(r"\bLIMIT\s+(\d+)", query, re.I)
    if any(int(lim) > 100 for lim in limits):
        raise ValueError("Maximum supported query limit is 100.")
    if re.search(r"\bSELECT\b", query, re.I) and not limits:
        query += "\nLIMIT 100"
    url = CELLAR + "?" + urllib.parse.urlencode(
        {"query": query, "format": "application/sparql-results+json"}
    )
    return get_json(urllib.request.Request(url, headers={
        "Accept": "application/sparql-results+json",
        "User-Agent": "Legal-OSINT-ReadOnly/0.1",
    }))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="source", required=True)
    oldp = sub.add_parser("oldp")
    group = oldp.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true")
    group.add_argument("--tool")
    oldp.add_argument("--args", default="{}")
    cellar = sub.add_parser("cellar")
    cellar.add_argument("--query", required=True)
    opts = parser.parse_args()
    try:
        if opts.source == "oldp":
            if opts.list:
                result = call_oldp("tools/list")
            else:
                args = json.loads(opts.args)
                if not isinstance(args, dict):
                    raise ValueError("--args must be a JSON object.")
                result = call_oldp("tools/call", {"name": opts.tool, "arguments": args})
        else:
            result = call_cellar(opts.query)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError) as exc:
        print(f"Retrieval failed: {exc}", file=sys.stderr)
        raise SystemExit(2)
if __name__ == "__main__":
    main()
