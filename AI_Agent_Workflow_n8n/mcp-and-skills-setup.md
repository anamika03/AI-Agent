# Section 5: Expanding with Oxylabs MCP & Agent Skills

Quick copy-paste commands and config snippets to show on screen during Section 5 ("Testing & Next Steps").

---

## 1. Oxylabs Remote MCP Server (Give Any AI Client Live Web Tools)

Endpoint:
`https://mcp.oxylabs.io/web-api-mcp`

Example MCP client configuration (works in Cursor, Claude Desktop, Windsurf, VS Code, or n8n's MCP Client Tool node):

```json
{
  "mcpServers": {
    "oxylabs-web-api": {
      "url": "https://mcp.oxylabs.io/web-api-mcp",
      "headers": {
        "Authorization": "Bearer YOUR_OXYLABS_API_KEY"
      }
    }
  }
}
```

---

## 2. Oxylabs Agent Skills (Teach Your Agent *How* to Use the Tools Well)

Install the official Oxylabs Web API skills into your coding agent (Claude Code, Cursor, Antigravity, Codex, etc.) with a single command:

```bash
npx skills add oxylabs/web-api-skills
```

### How MCP + Agent Skills Work Together
- **MCP Server** = Gives the agent *hands* (live Search, Scrape, JS rendering, geo-targeting).
- **Agent Skills** = Gives the agent *judgment* (when to search vs. scrape, how to structure queries, how to cite sources, and how to handle errors cleanly).
