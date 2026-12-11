# Visual Slides & Diagrams

Use these clean slides and diagrams during Sections 1, 2, 4, and 5 (you can preview this file in VS Code / Obsidian / Markdown Preview, or copy the Mermaid diagrams into Excalidraw / slides).

---

## Slide 1: Chatbot vs. AI Agent

| Feature | Standard Chatbot / LLM | AI Agent |
| :--- | :--- | :--- |
| **Input → Output** | Single prompt → single text reply | Goal → multi-step plan & execution |
| **Knowledge** | Frozen at training cutoff | Live web data, APIs, databases |
| **Actions** | Can only generate text | Can search, scrape, update CRMs, send emails |
| **Control Flow** | Human drives every step | Agent decides which tool to call next (loop) |
| **Example** | *"Write a cold email to Linear."* | *"Research Linear's site + recent news, score ICP fit, and draft a tailored email."* |

---

## Slide 2: AI Agents vs. Agentic AI

```mermaid
flowchart LR
    subgraph Single["Single AI Agent"]
        A["Lead Enrichment Agent\n(Research + Qualify + Draft)"]
    end

    subgraph System["Agentic AI System (Multi-Agent)"]
        B["Research Agent"] --> C["Qualification Agent"]
        C --> D["Outreach Writer Agent"]
        D --> E["CRM & Follow-Up Agent"]
    end
```

- **AI Agent:** One autonomous worker with a specific job and a set of tools.
- **Agentic AI:** The broader architecture/paradigm where one or more agents coordinate, plan, self-correct, and operate across an entire business workflow.

---

## Slide 3: The 4 Core Building Blocks of an AI Agent

```mermaid
flowchart TB
    User["Trigger / Goal\n(New Lead Added)"] --> Agent

    subgraph Agent["AI Agent"]
        Model["1. Model (The Brain)\nOpenAI / Claude / Gemini"]
        Instructions["2. Instructions (The Job Description)\nSystem Prompt + ICP Rubric"]
        Memory["3. Memory (The Notepad)\nShort-term scratchpad + Long-term context"]
        Tools["4. Tools (The Hands & Eyes)\nOxylabs Search + Oxylabs Scrape"]
    end

    Agent --> Output["Structured Output\nScore + Summary + Talking Points + Email"]
```

---

## Slide 4: Why Live Web Data Matters

```mermaid
flowchart LR
    Static["Static LLM Training Data\n❌ Stale pricing & funding\n❌ Hallucinated launches\n❌ Generic cold emails"]
    Live["LLM + Oxylabs Web API\n✅ Live search results (/v1/search)\n✅ Clean Markdown & JSON (/v1/scrape)\n✅ Handles JS rendering & bot blocks"]
```

---

## Slide 5: Our Sales & Lead Enrichment Workflow (n8n)

```mermaid
flowchart LR
    T["1. Trigger\nForm / Google Sheet"] --> A["2. AI Agent Node\n(LLM + System Prompt)"]
    A <--> S1["Tool 1: Oxylabs Search\n(/v1/search)\nCompany info & recent news"]
    A <--> S2["Tool 2: Oxylabs Scrape\n(/v1/scrape)\nHomepage / Pricing / News -> Markdown"]
    A --> P["3. Structured Output Parser\nEnforces JSON Schema"]
    P --> O["4. Save / Output\nUpdate Google Sheet / CRM / Draft Email"]
```

---

## Slide 6: Expanding Your Agent — MCP & Agent Skills

```mermaid
flowchart LR
    Client["AI Client / Coding Agent\n(Claude, Cursor, n8n, Antigravity)"]
    MCP["Oxylabs MCP Server\nhttps://mcp.oxylabs.io/web-api-mcp\n(Gives the agent HANDS)"]
    Skills["Oxylabs Agent Skills\nnpx skills add oxylabs/web-api-skills\n(Gives the agent JUDGMENT)"]

    Client --> MCP
    Client --> Skills
```
