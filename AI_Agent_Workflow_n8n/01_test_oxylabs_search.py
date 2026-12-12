"""
01_test_oxylabs_search.py
Quick standalone script to test the Oxylabs Web API /v1/search endpoint.

Usage:
    # Put OXYLABS_KEY=... in .env (or export OXYLABS_KEY / OXYLABS_API_KEY)
    python3 code/01_test_oxylabs_search.py "Linear app news 2026"
"""

import json
import os
import sys
import ssl
import urllib.error
import urllib.request

from pathlib import Path
from dotenv import load_dotenv
import certifi


# def load_dotenv() -> None:
#     """Minimal .env loader (no extra packages required)."""
#     for candidate in (Path.cwd() / ".env", Path(__file__).resolve().parent.parent / ".env"):
#         if candidate.exists():
#             for raw in candidate.read_text().splitlines():
#                 line = raw.strip()
#                 if line and not line.startswith("#") and "=" in line:
#                     k, v = line.split("=", 1)
#                     os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
#             break


def oxylabs_search(query: str, max_results: int = 5, location: str = "US") -> dict:
    load_dotenv()
    api_key = os.environ.get("OXYLABS_KEY") or os.environ.get("OXYLABS_API_KEY")
    if not api_key:
        raise ValueError("Missing OXYLABS_KEY (or OXYLABS_API_KEY) in environment or .env.")

    url = "https://webapi.oxylabs.io/v1/search"
    payload = {
        "query": query,
        "max_results": max_results,
        "location": location,
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Oxylabs API error {e.code}: {error_body}") from e


if __name__ == "__main__":
    search_query = sys.argv[1] if len(sys.argv) > 1 else "Linear app news 2026"
    print(f"Searching Oxylabs Web API for: {search_query!r}\n")

    data = oxylabs_search(search_query, max_results=5)
    results = data.get("results", [])

    for idx, item in enumerate(results, start=1):
        print(f"[{idx}] {item.get('title')}")
        print(f"    URL: {item.get('url')}")
        outline = item.get("outline") or []
        if outline:
            preview = outline[0][:200].replace("\n", " ")
            print(f"    Outline: {preview}...")
        print()
