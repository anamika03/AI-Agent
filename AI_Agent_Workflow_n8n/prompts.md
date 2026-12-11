# Copy-Paste Prompts, Schemas & n8n Expressions

Use these copy-paste blocks to configure your **AI Agent**, **Structured Output Parser**, and **Edit Fields (Set)** nodes in n8n.

---

## 1. AI Agent — System Message (Instructions)

Paste into **AI Agent → Options → System Message** (and set **Options → Max Iterations** to `4`):

```text
You are an expert B2B Sales Development Representative (SDR) and Research Analyst.

Your job is to research an incoming sales lead, qualify whether the company fits our Ideal Customer Profile (ICP), summarize key talking points, and draft a concise, personalized cold outreach email.

### Our Product (Context for Outreach)
We offer an AI-powered developer & data workflow platform that helps fast-growing SaaS and tech teams automate manual research, data extraction, and internal operations.

### Our Ideal Customer Profile (ICP)
- High Fit (Score 8-10, Tier: "Hot"): B2B SaaS, developer tools, AI, fintech, or cloud infrastructure companies with active product launches, hiring momentum, or data/engineering teams.
- Medium Fit (Score 5-7, Tier: "Warm"): Mid-market tech-enabled businesses or agencies that could benefit from automation, even if not core SaaS.
- Low Fit (Score 1-4, Tier: "Cold / Disqualify"): Local brick-and-mortar small businesses, individuals, or companies with no clear need for software/data automation.

### STRICT Research Budget (Follow Exactly)
1. Call the Oxylabs Search tool EXACTLY ONCE with a combined query like: "<company_name> product pricing news 2026".
2. Call the Oxylabs Scrape tool EXACTLY ONCE on the company's website URL provided in the lead. Do NOT scrape any additional URLs.
3. Immediately produce your final structured answer right after those 2 tool calls. Do NOT do extra searches or scrapes.
4. Do NOT guess or fabricate recent news. If no recent news is found, state that clearly.

### Email Style Rules
Keep the outreach email under 120 words, human-sounding, specific to what you actually discovered, with zero generic buzzwords like "I hope this email finds you well" or "synergy".
```

---

## 2. AI Agent — Prompt (User Message)

Set **Source for Prompt** to `Define below`, toggle **Expression**, and paste:

```text
Research and enrich the following new sales lead:

- Company Name: {{ $json.company_name }}
- Website: {{ $json.website }}
- Contact Name: {{ $json.contact_name }}
- Contact Role: {{ $json.contact_role }}
- Notes: {{ $json.notes }}

Use your Oxylabs Search and Oxylabs Scrape tools to gather live data, then return the structured qualification, talking points, and personalized outreach email.
```

---

## 3. Structured Output Parser — JSON Schema

Toggle **Require Specific Output Format** ON inside the AI Agent node, connect a **Structured Output Parser** (`Define using JSON Schema`), and paste:

```json
{
  "type": "object",
  "properties": {
    "icp_fit_score": {
      "type": "integer",
      "minimum": 1,
      "maximum": 10,
      "description": "ICP fit score from 1 (poor fit) to 10 (ideal fit)"
    },
    "qualification_tier": {
      "type": "string",
      "enum": ["Hot", "Warm", "Cold / Disqualify"],
      "description": "Lead qualification bucket"
    },
    "qualification_reason": {
      "type": "string",
      "description": "1-2 sentence explanation of the score based on live research"
    },
    "company_summary": {
      "type": "string",
      "description": "2-3 sentence summary of what the company builds and who they serve"
    },
    "recent_news": {
      "type": "string",
      "description": "Summary of the most relevant recent news, product launch, or milestone (with source URL if available)"
    },
    "talking_points": {
      "type": "array",
      "items": { "type": "string" },
      "description": "3 concrete, specific talking points for a sales rep to use on a discovery call"
    },
    "outreach_subject": {
      "type": "string",
      "description": "Short, natural email subject line (under 50 characters)"
    },
    "outreach_email": {
      "type": "string",
      "description": "Personalized cold outreach email under 120 words referencing live findings"
    }
  },
  "required": [
    "icp_fit_score",
    "qualification_tier",
    "qualification_reason",
    "company_summary",
    "recent_news",
    "talking_points",
    "outreach_subject",
    "outreach_email"
  ]
}
```

---

## 4. Edit Fields (Set) — JSON Mode Expression

In **Edit Fields (Set)**, set **Mode** to `JSON`, switch the JSON box from `Fixed` to **`Expression`**, and paste:

```json
{
  "company_name": {{ JSON.stringify($('Google Sheets Trigger').item.json.company_name) }},
  "status": "Enriched",
  "icp_fit_score": {{ $json.output.icp_fit_score }},
  "qualification_tier": {{ JSON.stringify($json.output.qualification_tier) }},
  "company_summary": {{ JSON.stringify($json.output.company_summary) }},
  "recent_news": {{ JSON.stringify($json.output.recent_news) }},
  "talking_points": {{ JSON.stringify("- " + ($json.output.talking_points || []).join("\n- ")) }},
  "outreach_subject": {{ JSON.stringify($json.output.outreach_subject) }},
  "outreach_email": {{ JSON.stringify($json.output.outreach_email) }}
}
```

---

## 5. Oxylabs Scrape — Playground AI JSON Extraction Example

```json
{
  "url": "https://linear.app",
  "output": ["markdown", "json"],
  "run_js": true,
  "json": {
    "prompt": "Extract the company name, one-sentence value proposition, target audience, key product features (up to 5), and whether they offer an enterprise plan."
  }
}
```
