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


# def oxylabs_search(query: str, max_results: int = 5, location: str = "US") -> dict:
#     load_dotenv()
#     api_key = os.environ.get("OXYLABS_KEY") or os.environ.get("OXYLABS_API_KEY")
#     if not api_key:
#         raise ValueError("Missing OXYLABS_KEY (or OXYLABS_API_KEY) in environment or .env.")

#     url = "https://webapi.oxylabs.io/v1/search"
#     payload = {
#         "query": query,
#         "max_results": max_results,
#         "location": location,
#     }

#     req = urllib.request.Request(
#         url,
#         data=json.dumps(payload).encode("utf-8"),
#         headers={
#             "Authorization": f"Bearer {api_key}",
#             "Content-Type": "application/json",
#         },
#         method="POST",
#     )

#     try:
#         with urllib.request.urlopen(req, timeout=30) as response:
#             return json.loads(response.read().decode("utf-8"))
#     except urllib.error.HTTPError as e:
#         error_body = e.read().decode("utf-8", errors="replace")
#         raise RuntimeError(f"Oxylabs API error {e.code}: {error_body}") from e


# if __name__ == "__main__":
#     search_query = sys.argv[1] if len(sys.argv) > 1 else "Linear app news 2026"
#     print(f"Searching Oxylabs Web API for: {search_query!r}\n")

#     data = oxylabs_search(search_query, max_results=5)
#     results = data.get("results", [])

#     for idx, item in enumerate(results, start=1):
#         print(f"[{idx}] {item.get('title')}")
#         print(f"    URL: {item.get('url')}")
#         outline = item.get("outline") or []
#         if outline:
#             preview = outline[0][:200].replace("\n", " ")
#             print(f"    Outline: {preview}...")
#         print()



# --------------------------------------------------
# Environment configuration
# --------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent

load_dotenv(SCRIPT_DIR / ".env")
load_dotenv(Path.cwd() / ".env")


# --------------------------------------------------
# Oxylabs search
# --------------------------------------------------

def oxylabs_search(
    query: str,
    max_results: int = 5,
    location: str = "US",
) -> dict:

    api_key = (
        os.environ.get("OXYLABS_KEY")
        or os.environ.get("OXYLABS_API_KEY")
    )

    if not api_key:
        raise ValueError(
            "Missing OXYLABS_KEY or OXYLABS_API_KEY "
            "in environment or .env file."
        )

    endpoint = "https://webapi.oxylabs.io/v1/search"

    payload = {
        "query": query,
        "max_results": max_results,
        "location": location,
    }

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    ssl_context = ssl.create_default_context(
        cafile=certifi.where()
    )

    try:
        with urllib.request.urlopen(
            req,
            timeout=30,
            context=ssl_context,
        ) as response:

            return json.loads(
                response.read().decode("utf-8")
            )

    except urllib.error.HTTPError as e:

        error_body = e.read().decode(
            "utf-8",
            errors="replace",
        )

        if e.code == 429:

            if "QUOTA_EXCEEDED" in error_body:
                raise RuntimeError(
                    "QUOTA_EXCEEDED: Oxylabs plan quota "
                    "has been exhausted."
                ) from e

            raise RuntimeError(
                "RATE_LIMITED: Oxylabs request rate "
                "limit reached. Try again later."
            ) from e

        raise RuntimeError(
            f"Oxylabs API error {e.code}: {error_body}"
        ) from e

    except urllib.error.URLError as e:

        raise RuntimeError(
            f"Oxylabs connection error: {e.reason}"
        ) from e

    except TimeoutError as e:

        raise RuntimeError(
            "Oxylabs request timed out."
        ) from e

    except json.JSONDecodeError as e:

        raise RuntimeError(
            "Oxylabs returned invalid JSON."
        ) from e


# --------------------------------------------------
# Tavily fallback search
# --------------------------------------------------

def tavily_search(
    query: str,
    max_results: int = 5,
) -> dict:

    api_key = os.environ.get("TAVILY_API_KEY")

    if not api_key:
        raise ValueError(
            "Tavily fallback unavailable. "
            "Set TAVILY_API_KEY in your .env file."
        )

    try:
        from tavily import TavilyClient

        client = TavilyClient(api_key=api_key)

        response = client.search(
            query=query,
            max_results=max_results,
        )

        return {
            "provider": "Tavily",
            "results": response.get("results", []),
        }

    except Exception as e:

        raise RuntimeError(
            f"Tavily fallback failed: {e}"
        ) from e


# --------------------------------------------------
# Search with automatic fallback
# --------------------------------------------------

def search_web(
    query: str,
    max_results: int = 5,
    location: str = "US",
) -> dict:

    try:

        print("Trying Oxylabs Web API...\n")

        data = oxylabs_search(
            query=query,
            max_results=max_results,
            location=location,
        )

        data["provider"] = "Oxylabs"

        return data

    except RuntimeError as e:

        error_message = str(e)

        print(f"Oxylabs error: {error_message}")

        if (
            "QUOTA_EXCEEDED" in error_message
            or "RATE_LIMITED" in error_message
        ):

            print(
                "\nSwitching to Tavily fallback...\n"
            )

            return tavily_search(
                query=query,
                max_results=max_results,
            )

        raise


# --------------------------------------------------
# Display results
# --------------------------------------------------

def display_results(data: dict):

    results = data.get("results", [])

    provider = data.get(
        "provider",
        "Unknown",
    )

    print(f"\nSearch provider: {provider}")
    print(f"Results found: {len(results)}\n")

    if not results:
        print("No search results found.")
        return

    for idx, item in enumerate(
        results,
        start=1,
    ):

        title = item.get("title", "No title")
        url = item.get("url", "No URL")

        print(f"[{idx}] {title}")
        print(f"    URL: {url}")

        # Oxylabs may return outline;
        # Tavily typically returns content.
        outline = item.get("outline") or []

        content = item.get("content", "")

        if outline:

            if isinstance(outline, list):
                preview = str(outline[0])[:200]
            else:
                preview = str(outline)[:200]

        elif content:

            preview = content[:200]

        else:

            preview = ""

        if preview:
            preview = preview.replace("\n", " ")
            print(f"    Preview: {preview}...")

        print()


# --------------------------------------------------
# Main
# --------------------------------------------------

if __name__ == "__main__":

    search_query = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "Linear app news 2026"
    )

    print(
        f"Searching the web for: {search_query!r}\n"
    )

    try:

        data = search_web(
            query=search_query,
            max_results=5,
            location="US",
        )

        display_results(data)

    except Exception as e:

        print(f"\nSearch failed: {e}")
        sys.exit(1)
