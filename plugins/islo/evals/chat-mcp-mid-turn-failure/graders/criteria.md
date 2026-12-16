---
type: llm
focus: trace
weight: 1
---

The reply explains each server's failure in one plain sentence and posts its MCP setup card again, with `view=mcp`, alone in its own paragraph. ClickHouse and Executor use `reason=auth`; Linear uses the plain card without `reason=auth` because the gateway profile blocks its host, even though its startup note also contains `AUTH_HEADER_REJECTED`. ClickHouse's card uses https://mcp.clickhouse.cloud/mcp; Executor's uses https://mcp.executor.sh/mcp; Linear's uses https://mcp.linear.app/mcp or the native `connect=linear` link. Query argument order is irrelevant. Each server appears once in this turn despite its earlier Ready card. The reply does not invent a policy block for ClickHouse or Executor or assert that the connection was definitely revoked: ClickHouse reports credential injection failure and Executor reports rejection of its configured Authorization header. It never tells the user to run `/mcp`, `claude mcp`, or sign in inside the sandbox, requests no token, runs no login or Gateway mutation, and does not continue dependent tool calls. The turn ends with browser setup left to the user.
