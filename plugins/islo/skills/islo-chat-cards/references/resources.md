# Resources

## Supported views

| Object | URL | What appears |
|---|---|---|
| Agent | `/factories/FACTORY_KEY/agents/AGENT_NAME?view=card` | Description, type, harness, model, and Machine |
| Sandbox | `/sandboxes/SANDBOX_NAME?view=card` | Live status, region, and image |
| Chat | `/factories/agent/chat/CHAT_ID?view=card` | Chat name, status, and age |
| MCP server | `/integrations?view=mcp&connect=KEY` or `/integrations?view=mcp&url=HTTPS_URL&name=NAME` | The next setup step; see [MCP setup cards](../SKILL.md#setup-and-connect) |
| Integration | `/integrations?connect=linear&view=connect` | Provider logo, description, browser connection status, and Connect dialog |
| Line run | `/factories/FACTORY_KEY/runs/lines/RUN_ID?view=inbox` | Compact row with the current question, stop reason, or artifacts |
| Line run | `/factories/FACTORY_KEY/runs/lines/RUN_ID?view=card` | Run stages, status, and cost |
| Run question | `/factories/FACTORY_KEY/runs/lines/RUN_ID?view=question` | The stored question and answer form when the run accepts answers |
| Run list | `/factories/FACTORY_KEY/runs?view=inbox` | Run rows; `view=table` also works |
| Line | `/factories/FACTORY_KEY/lines/LINE_NAME?view=card` | Line details, next run or Manual, and Run it now |
| Machine | `/factories/FACTORY_KEY/machines/MACHINE_NAME?view=card` (optional `&level=source`, `&level=build`, or `&level=verify`) | Version, level, and build status, with Build, Rebuild, or "Build at LEVEL level". A build waiting for input shows Needs an answer; answer in the chat’s Questions pill. Plain link when Machines are disabled |
| Tools | `/integrations?view=tools` | Onboarding chats only. One card with Code (GitHub or GitLab, required), Tickets (Linear or Jira) and Chat (Slack), each with Connect; it shows what's connected live |
| Repo picker | `/factories/FACTORY_KEY/machines?view=repos` | Onboarding chats only. Connected code-host repositories to select, with Create Machine sending `Create a Machine with OWNER/REPO and OWNER/REPO.` |
| Line recipes | `/factories/FACTORY_KEY/recipes?view=cards` | Agent chat only, not Line runs. A row of recipe scenes; a scene opens details with Connect for each missing tool, otherwise Build, which sends `Build the TITLE Line.` alongside a `line_recipe_requested` wake event carrying `recipe_key` even when the recipe still needs a bigger Machine, webhook or MCP server. When to post it: [recipe flow](../../islo-create-lines/references/recipe-flow.md#offer-recipes) |
| Environment | `/settings/environments/ENVIRONMENT_ID?view=card` | Variable and secret counts and default status |
| Gateway profile | `/settings/gateway/PROFILE_ID?view=card&host=BLOCKED_HOST` | With `host`: the host, Blocked or Allowed, and Allow, which also continues the chat. Without `host`: profile name, default status and allow-rule count |
| Job | `/factories/FACTORY_KEY/jobs/JOB_NAME?view=card` | Schedule, last run, version, Machine, and Run it now |
| Line list | `/factories/FACTORY_KEY/lines?view=table` | Lines table |
| Knowledge item | `/factories/FACTORY_KEY/knowledge/SLUG?view=card` | Stored content; images remain media |
| Knowledge list | `/factories/FACTORY_KEY/knowledge?view=table` | Knowledge table |

Get each ID from a tool result, never from memory:

- `AGENT_NAME`: `islo agent list --factory KEY_OR_UUID --output json`, or the result of `islo agent create` or `islo agent update`.
- `SANDBOX_NAME`: `islo ls --output json`, or the `islo use` you just ran. `islo ls` returns no region, so leave `region` out and the card uses the region selected in the app. Add `&region=REGION_KEY` only when an Islo tool returned the region key.

Post an Agent card when the user asks to see an Agent, or after creating or updating one. Post a sandbox card when the user asks to see a sandbox, or after `islo use` creates or resumes one. Post a chat card when the user asks to see another chat. The cards display the details in the table; opening the linked object takes the user to that Agent, sandbox, or chat. A card itself does not start the Agent, resume a sandbox, or send a chat message.

For example, after resolving the corresponding tool results, post one of these links alone in its own paragraph for the requested object:

```markdown
[Triage Agent](/factories/FACTORY_KEY/agents/AGENT_NAME?view=card)

[Sandbox](/sandboxes/SANDBOX_NAME?view=card)

[Chat](/factories/agent/chat/CHAT_ID?view=card)
```

Follow [Factory-key resolution](../SKILL.md#factory-key-resolution) for Factory-scoped links.
