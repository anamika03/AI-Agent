"""
03_lead_enrichment_agent.py
Pure Python implementation of the Sales & Lead Enrichment AI Agent.
Mirrors the exact architecture built visually in n8n:
  - Model (OpenAI GPT-4.1)
  - Instructions (System Prompt + ICP rubric)
  - Memory (Conversation messages list during the agent loop)
  - Tools (Oxylabs Web API /v1/search and /v1/scrape)

Setup:
    pip install openai requests
    # Add OXYLABS_KEY and OPENAI_API_KEY to .env (or export them)
    python3 code/03_lead_enrichment_agent.py
"""

import json
import os
from pathlib import Path
import requests
from openai import OpenAI
from dotenv import load_dotenv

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



load_dotenv(override=True)  # Load .env from current dir or parent dir, if present

# ---------------------------------------------------------------------------
# 1. Configuration & Clients
# ---------------------------------------------------------------------------
OXYLABS_API_KEY = os.environ.get("OXYLABS_KEY") or os.environ.get("OXYLABS_API_KEY")
if not OXYLABS_API_KEY:
    raise ValueError("Missing OXYLABS_KEY (or OXYLABS_API_KEY) in environment or .env.")

OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4.1")
client = OpenAI()  # Reads OPENAI_API_KEY from environment / .env


# ---------------------------------------------------------------------------
# 2. Tool Implementations (Oxylabs Web API)
# ---------------------------------------------------------------------------
def oxylabs_search(query: str, max_results: int = 5, location: str = "US") -> str:
    """Search the live web using Oxylabs Web API /v1/search."""
    resp = requests.post(
        "https://webapi.oxylabs.io/v1/search",
        headers={
            "Authorization": f"Bearer {OXYLABS_API_KEY}",
            "Content-Type": "application/json",
        },
        json={"query": query, "max_results": max_results, "location": location},
        timeout=30,
    )
    resp.raise_for_status()
    results = resp.json().get("results", [])
    trimmed = [
        {
            "title": r.get("title"),
            "url": r.get("url"),
            "outline": (r.get("outline") or [])[:3],
        }
        for r in results
    ]
    return json.dumps(trimmed, indent=2)


def oxylabs_scrape(url: str, run_js: bool = True) -> str:
    """Scrape a web page into clean Markdown using Oxylabs Web API /v1/scrape."""
    resp = requests.post(
        "https://webapi.oxylabs.io/v1/scrape",
        headers={
            "Authorization": f"Bearer {OXYLABS_API_KEY}",
            "Content-Type": "application/json",
        },
        json={"url": url, "output": ["markdown"], "run_js": run_js},
        timeout=90,
    )
    resp.raise_for_status()
    data = resp.json()
    first = (data.get("results") or [data])[0] if isinstance(data.get("results"), list) else data
    markdown = first.get("markdown") or ""
    # Truncate to keep token usage predictable and fast
    return markdown[:8000]


# ---------------------------------------------------------------------------
# 3. Tool Definitions (What the LLM sees)
# ---------------------------------------------------------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "oxylabs_search",
            "description": (
                "Search the live web for company info, product positioning, "
                "pricing, or recent news."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query string"},
                    "max_results": {
                        "type": "integer",
                        "description": "Number of results (1-10)",
                        "default": 5,
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "oxylabs_scrape",
            "description": (
                "Scrape a specific web page URL into clean Markdown text. "
                "Use on company homepages, about pages, pricing pages, or news articles."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Full URL to scrape"},
                    "run_js": {
                        "type": "boolean",
                        "description": "Render JavaScript (true for modern SaaS sites)",
                        "default": True,
                    },
                },
                "required": ["url"],
            },
        },
    },
]

TOOL_DISPATCH = {
    "oxylabs_search": oxylabs_search,
    "oxylabs_scrape": oxylabs_scrape,
}


# ---------------------------------------------------------------------------
# 4. System Instructions (The Agent's Role & ICP Rubric)
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """
You are an expert B2B Sales Development Representative (SDR) and Research Analyst.
Your job is to research an incoming sales lead using your live web tools, qualify
them against our Ideal Customer Profile (ICP), summarize talking points, and draft
a personalized outreach email.

Our Product: An AI-powered developer & data workflow platform that helps SaaS and
tech teams automate research, web data extraction, and internal operations.

ICP Rubric:
- Hot (8-10): B2B SaaS, dev tools, AI, fintech, or cloud companies with active launches or engineering/data teams.
- Warm (5-7): Tech-enabled mid-market companies or agencies that could benefit from automation.
- Cold / Disqualify (1-4): Local brick-and-mortar small businesses or non-tech orgs.

Process:
1. Call `oxylabs_search` for company info and recent news.
2. Call `oxylabs_scrape` on the company's homepage or a relevant news/pricing page.
3. Return ONLY valid JSON with keys:
   icp_fit_score (1-10), qualification_tier ("Hot" | "Warm" | "Cold / Disqualify"),
   qualification_reason, company_summary, recent_news, talking_points (list of 3 strings),
   outreach_subject, outreach_email (under 120 words, no generic filler).
""".strip()


# ---------------------------------------------------------------------------
# 5. The Agent Loop (Think -> Call Tool -> Observe -> Repeat -> Final JSON)
# ---------------------------------------------------------------------------
def enrich_lead(lead: dict, max_steps: int = 6) -> dict:
    # Short-term memory for this agent run
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Research and enrich this lead:\n"
                f"- Company: {lead['company_name']}\n"
                f"- Website: {lead['website']}\n"
                f"- Contact: {lead['contact_name']} ({lead['contact_role']})\n"
                f"- Notes: {lead.get('notes', 'None')}"
            ),
        },
    ]

    for step in range(1, max_steps + 1):
        print(f"--- Agent Step {step} ---")
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message
        messages.append(msg)

        # If the model didn't request any tools, we have our final answer!
        if not msg.tool_calls:
            raw_text = (msg.content or "").strip()
            if raw_text.startswith("```"):
                raw_text = raw_text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            return json.loads(raw_text)

        # Otherwise, execute each requested tool and feed results back into memory
        for tc in msg.tool_calls:
            fn_name = tc.function.name
            fn_args = json.loads(tc.function.arguments)
            print(f"  -> Calling tool: {fn_name}({fn_args})")
            try:
                tool_output = TOOL_DISPATCH[fn_name](**fn_args)
            except Exception as exc:
                tool_output = f"Tool error: {exc}"

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": tool_output,
                }
            )

    raise RuntimeError("Agent reached max_steps without returning a final answer.")


if __name__ == "__main__":
    sample_lead = {
        "company_name": "Linear",
        "website": "https://linear.app",
        "contact_name": "Sarah Chen",
        "contact_role": "VP of Operations",
        "notes": "Inbound demo request - interested in scaling workflow automation",
    }

    result = enrich_lead(sample_lead)
    print("\n=== ENRICHED LEAD OUTPUT ===")
    print(json.dumps(result, indent=2))
