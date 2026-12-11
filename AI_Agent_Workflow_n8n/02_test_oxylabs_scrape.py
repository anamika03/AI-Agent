"""
02_test_oxylabs_scrape.py
Quick standalone script to test the Oxylabs Web API /v1/scrape endpoint
returning clean Markdown (and optionally AI-extracted structured JSON).

Usage:
    # Put OXYLABS_KEY=... in .env (or export OXYLABS_KEY / OXYLABS_API_KEY)
    python3 code/02_test_oxylabs_scrape.py "https://linear.app"
"""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional


def load_dotenv() -> None:
    """Minimal .env loader (no extra packages required)."""
    for candidate in (Path.cwd() / ".env", Path(__file__).resolve().parent.parent / ".env"):
        if candidate.exists():
            for raw in candidate.read_text().splitlines():
                line = raw.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            break


def oxylabs_scrape(
    url_to_scrape: str,
    extract_prompt: Optional[str] = None,
    run_js: bool = True,
) -> dict:
    load_dotenv()
    api_key = os.environ.get("OXYLABS_KEY") or os.environ.get("OXYLABS_API_KEY")
    if not api_key:
        raise ValueError("Missing OXYLABS_KEY (or OXYLABS_API_KEY) in environment or .env.")

    endpoint = "https://webapi.oxylabs.io/v1/scrape"
    payload = {
        "url": url_to_scrape,
        "output": ["markdown"],
        "run_js": run_js,
    }

    if extract_prompt:
        payload["output"].append("json")
        payload["json"] = {"prompt": extract_prompt}

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Oxylabs API error {e.code}: {error_body}") from e


if __name__ == "__main__":
    target_url = sys.argv[1] if len(sys.argv) > 1 else "https://linear.app"
    prompt = (
        "Extract the company name, one-sentence value proposition, target audience, "
        "top 5 product features, and whether they offer an enterprise plan."
    )

    print(f"Scraping {target_url} with Oxylabs Web API...\n")
    data = oxylabs_scrape(target_url, extract_prompt=prompt)

    # Handle both list-based {"results": [...]} and direct object responses
    first = (data.get("results") or [data])[0] if isinstance(data.get("results"), list) else data
    markdown_text = first.get("markdown") or ""
    structured_json = first.get("json")

    print(f"=== MARKDOWN PREVIEW (first 600 of {len(markdown_text)} chars) ===")
    print(markdown_text[:600])
    if structured_json is not None:
        print("\n=== EXTRACTED STRUCTURED JSON ===")
        print(json.dumps(structured_json, indent=2))
