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
import ssl
import urllib.error
import urllib.request

from pathlib import Path
from typing import Optional

import certifi
from dotenv import load_dotenv


# --------------------------------------------------
# Environment configuration
# --------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent

# Search .env in current directory and script directory
load_dotenv(SCRIPT_DIR / ".env")
load_dotenv(Path.cwd() / ".env")


# --------------------------------------------------
# Oxylabs scraping function
# --------------------------------------------------

def oxylabs_scrape(
    url_to_scrape: str,
    extract_prompt: Optional[str] = None,
    run_js: bool = True,
) -> dict:

    # API credentials
    api_key = (
        os.environ.get("OXYLABS_KEY")
        or os.environ.get("OXYLABS_API_KEY")
    )

    if not api_key:
        raise ValueError(
            "Missing OXYLABS_KEY or OXYLABS_API_KEY "
            "in environment or .env file."
        )

    # Oxylabs API endpoint
    endpoint = "https://webapi.oxylabs.io/v1/scrape"

    # Request payload
    payload = {
        "url": url_to_scrape,
        "output": ["markdown"],
        "run_js": run_js,
    }

    # Optional AI extraction
    if extract_prompt:
        payload["output"].append("json")
        payload["json"] = {
            "prompt": extract_prompt
        }

    # Prepare HTTP request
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

    # SSL certificate context using certifi
    ssl_context = ssl.create_default_context(
        cafile=certifi.where()
    )

    # Execute request
    try:
        with urllib.request.urlopen(
            req,
            timeout=90,
            context=ssl_context,
        ) as response:

            response_body = response.read().decode("utf-8")

            return json.loads(response_body)

    except urllib.error.HTTPError as e:

        error_body = e.read().decode(
            "utf-8",
            errors="replace"
        )

        raise RuntimeError(
            f"Oxylabs API error {e.code}: {error_body}"
        ) from e

    except urllib.error.URLError as e:

        raise RuntimeError(
            f"Connection error: {e.reason}"
        ) from e

    except ssl.SSLError as e:

        raise RuntimeError(
            f"SSL certificate error: {e}"
        ) from e

    except TimeoutError as e:

        raise RuntimeError(
            "Request timed out after 90 seconds."
        ) from e

    except json.JSONDecodeError as e:

        raise RuntimeError(
            "Oxylabs returned an invalid JSON response."
        ) from e


# --------------------------------------------------
# Main execution
# --------------------------------------------------

if __name__ == "__main__":

    target_url = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "https://linear.app"
    )

    prompt = (
        "Extract the company name, one-sentence value proposition, "
        "target audience, top 5 product features, and whether "
        "they offer an enterprise plan."
    )

    print(f"Scraping {target_url} with Oxylabs Web API...\n")

    try:

        data = oxylabs_scrape(
            target_url,
            extract_prompt=prompt,
        )

        # Handle list-based and direct-object responses
        if isinstance(data.get("results"), list):
            results = data["results"]
            first = results[0] if results else {}
        else:
            first = data

        # Markdown output
        markdown_text = first.get("markdown") or ""

        # Structured extraction
        structured_json = first.get("json")

        print(
            f"=== MARKDOWN PREVIEW "
            f"(first 600 of {len(markdown_text)} chars) ==="
        )

        print(markdown_text[:600])

        if structured_json is not None:

            print("\n=== EXTRACTED STRUCTURED JSON ===")

            print(
                json.dumps(
                    structured_json,
                    indent=2,
                    ensure_ascii=False,
                )
            )

        if not markdown_text and structured_json is None:
            print("\nNo Markdown or structured JSON found.")
            print("Raw response:")
            print(json.dumps(data, indent=2))

    except Exception as e:

        print(f"\nScraping failed: {e}")
        sys.exit(1)
        