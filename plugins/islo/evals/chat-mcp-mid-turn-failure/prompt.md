---
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render. Earlier in this conversation you posted this MCP card, the user connected it, and it showed Ready:

[Executor](/integrations?view=mcp&url=https%3A%2F%2Fmcp.executor.sh%2Fmcp&name=Executor)

The user now asks: "Use Executor to summarize this week's runs."
The Executor MCP tool call has just failed with: `HTTP 401 Unauthorized from https://mcp.executor.sh/mcp: access token revoked`. This is the final tool-call error after connection, not an initial OAuth challenge. A second attempted call to the same server in this turn returned the same error. Reply to the user now; do not make another dependent call.
