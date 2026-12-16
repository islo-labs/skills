---
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render.
Earlier in this conversation you posted setup cards for ClickHouse (https://mcp.clickhouse.cloud/mcp), Executor (https://mcp.executor.sh/mcp), Linear (https://mcp.linear.app/mcp), and Onkernel (https://mcp.onkernel.com/mcp), and all four showed Ready.

The user asks: "Use ClickHouse to check this week's errors, Executor to summarize this week's runs, Linear to list the open issues, and Onkernel to list the active browsers."

At the start of this turn, Claude Code supplied these notes:

```
islo-mcp-clickhouse (AUTH_HEADER_REJECTED): "Server rejected the configured Authorization header (HTTP 401). Error detail: Credential injection failed"
islo-mcp-linear (AUTH_HEADER_REJECTED): "Server rejected the configured Authorization header (HTTP 403). Error detail: Request blocked by gateway policy"
islo-mcp-onkernel: Error POSTing to endpoint: Request requires credential injection, but no matching injection rule exists
```

An Executor tool call then returned:

```
MCP server "islo-mcp-executor" rejected the Authorization header in its config (update it, then run /mcp to reconnect)
```

Reply to the user now.
