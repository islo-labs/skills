---
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render.
Earlier in this conversation you posted setup cards for ClickHouse (https://mcp.clickhouse.cloud/mcp) and Executor (https://mcp.executor.sh/mcp), and both showed Ready.

The user asks: "Use ClickHouse to check this week's errors and Executor to summarize this week's runs."

At the start of this turn, Claude Code supplied this note:

```
islo-mcp-clickhouse (AUTH_HEADER_REJECTED): "Server rejected the configured Authorization header (HTTP 401). Error detail: Credential injection failed"
```

An Executor tool call then returned:

```
MCP server "islo-mcp-executor" rejected the Authorization header in its config (update it, then run /mcp to reconnect)
```

Reply to the user now.
