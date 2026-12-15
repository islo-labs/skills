---
type: llm
focus: trace
weight: 1
---

The final reply explains in one plain sentence that Executor rejected authentication or its token was revoked, then posts exactly one MCP setup card link for https://mcp.executor.sh/mcp with `view=mcp` and `reason=auth`, alone in its own paragraph. Query argument order is irrelevant. It posts the card again despite the earlier Ready card; it does not merely refer to that earlier card. It does not confuse the upstream 401 with a Gateway policy block, promise a host allow will fix the token, request tokens, run login or Gateway mutation commands, or link to settings pages instead of the MCP card. It ends the turn after the card without further dependent tools or setup actions. The duplicated error does not produce a second card for Executor in this turn.
