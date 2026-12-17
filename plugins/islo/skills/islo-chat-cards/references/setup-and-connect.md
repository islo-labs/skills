# Setup And Connect

## Integration connect cards

After the [approval boundary](../../islo-create-lines/SKILL.md#approval-before-effects), check every provider the request needs, including triggers and tools, before resource commands.

Check that the approved blueprint has no unresolved choices or required selectors. If incomplete, return to [design and approval](../../islo-create-lines/SKILL.md#approval-before-effects) before starting this gate.

1. Follow the integrations skill's [connection status check](../../integrations/SKILL.md#check-connection-status) for every needed provider and required scope. Do not send a card for a connected provider.
2. If a needed provider is missing, check whether its card already appeared in an earlier assistant reply in this conversation. If it has, refer to that earlier card in plain text, such as "Use the Slack card above to reconnect." Do not emit another connect link. Otherwise, send its card and remember the provider ID as already shown. In either case, wait for the user to say they are done. Do not create or deploy while waiting, or while any needed provider remains missing or pending owner approval.
3. After the user says done, run `islo status -o json` again. Continue only when all needed providers are connected. If a provider is still missing, explain that status and wait; do not repeat its card.

For **unknown** status as defined in the [integrations skill](../../integrations/SKILL.md#check-connection-status), apply this fallback. Tell the user you could not check. Unless they say the provider is connected, use step 2 to send its first card or refer to its earlier card. Wait and re-check after they say done. When status remains unknown, the user's explicit confirmation that the provider is connected in the required scope is sufficient to continue; never override a reliable missing result with that fallback. Never claim a provider is connected without a positive status result or the user's word.

Send at most one card per provider per conversation, including retries and debugging. Track the provider IDs whose cards have appeared across the whole conversation, and preserve them in any conversation summary. Successful connection, creation, deployment, and later disconnection never clear that history. A provider becoming missing again changes its connection status, not whether its card was already shown. Put a first card's link alone in its own paragraph. Do not add a notice-style lead-in such as “Linear is required:”. At most one plain sentence may tie the provider to the user's goal:

```markdown
To start from Linear labels, connect Linear.

[Linear](/integrations?connect=linear&view=connect)
```

Integrations belong to the tenant, so use `/integrations`, without a Factory prefix. Use a known preset id, such as `github`, `gitlab`, `slack`, `linear`, `sentry`, `notion`, `atlassian`, `anthropic`, `cursor`, or `openai`. Unknown providers remain plain links. The same URL outside chat opens the dialog on the integrations page.

The browser card shows not connected, pending owner approval, or Connected with Tenant or Personal scope. Connect opens the existing dialog over chat. OAuth returns to the conversation, and the card refreshes on return and window focus. Browser refresh alone is not confirmation to resume work. Do not run `islo login --tool` in a sandbox. Use `islo factory triggers list` for the event catalog; `--with-status` is not the sandbox connection check.

When a trigger does not fire or a provider call fails, run `islo status -o json` and apply the same missing/unknown checks before retrying dependent work. If the provider needs reconnection, check its card history using step 2, even after a successful deployment. Refer to an earlier card in plain text when one exists; otherwise send its first card. Wait for confirmation and a status recheck before retrying. A connection does not authorize provider events or external writes; those still require the approved effects checklist.


## MCP setup cards

When the user asks to add, connect, or use an MCP server in this chat, post one MCP setup card. The card does every step in the browser with the user's session. It adds the server, connects it, offers to allow the host when this chat's Gateway profile blocks it, and turns the MCP on for this chat. Don't ask for tokens, don't run login commands, and don't link the Integrations or Gateway pages.

1. Choose the link:
   - Built-in MCP: `/integrations?view=mcp&connect=KEY`, where KEY is `linear`, `notion`, `atlassian`, or `sentry-mcp-built-in`.
   - Any other MCP: `/integrations?view=mcp&url=HTTPS_URL&name=NAME`. URL-encode both values. Only `https://` URLs draw a card. Use the URL and name supplied by the user or a tool result; never guess a server address. The card matches the host to a server the tenant already added, so you don't need its key.
2. Post the link alone in its own paragraph. At most one plain sentence before it may tie the MCP to the user's goal. Default to the card alone.
3. End the turn. The user clicks each step: Add, Connect, Reconnect, Allow host, or Turn on, as needed, then Ready. When the card is ready, Continue sends the user's request again with the MCP attached. Use the MCP in that turn.

```markdown
[Executor](/integrations?view=mcp&url=https%3A%2F%2Fmcp.executor.sh%2Fmcp&name=Executor)
```

When an MCP fails to connect, or an MCP tool call fails with an auth or policy error, stop dependent work and post its card again once per server per turn even if an earlier card says Ready. Put one sentence naming that server's reported reason immediately before each card, then end the turn.

- Use the plain card for "Request blocked by gateway policy" (the gateway profile blocks the host) or "requires credential injection" (the gateway has no matching credential injection rule for this MCP); these override auth markers, including `AUTH_HEADER_REJECTED`.
- Add `&reason=auth` for "Credential injection failed", `AUTH_HEADER_REJECTED`, "rejected the Authorization header", "Authentication required", or HTTP 401; describe "Credential injection failed" as the gateway being unable to supply credentials, without claiming a revoked token.
- Never tell the user to run `/mcp`, `claude mcp`, or sign in inside the sandbox, even if Claude suggests it; use the card instead.

```markdown
The gateway could not inject credentials for the Executor MCP.

[Executor](/integrations?view=mcp&url=https%3A%2F%2Fmcp.executor.sh%2Fmcp&name=Executor&reason=auth)
```

For setup requests without a new failure, refer to the existing MCP card instead of repeating it.

This card turns the MCP on for this chat only. For an MCP that a Line's Agent needs, list it in the Line draft and follow [agents-and-managers.md](../../islo-create-lines/references/agents-and-managers.md#validate-and-connect-agents).


## Gateway profile cards

When a Machine build or run is blocked by Gateway egress policy, post the card for the Machine's attached Gateway profile, with the blocked hostname from the error or tool result:

```markdown
[Allow the package registry](/settings/gateway/PROFILE_ID?view=card&host=registry.npmjs.org)
```

Use the profile name or ID that `islo factory machine get MACHINE_NAME` reports; a Machine with none uses `default`. Never guess the profile or host. The profile belongs to the tenant, so the URL has no Factory prefix. Put one card link alone in its own paragraph, with at most one plain sentence tying it to the blocked work.

`host` must be one plain hostname using letters, digits, dots and hyphens. URL-encode it, and never include a wildcard, scheme, port or path. Omit `host` to show just the profile. Invalid host values also show the profile without an Allow button.

The card shows the full host and offers **Allow** only when it is blocked. Rendering a card never changes policy: the user must click, using their own browser permissions. Allow saves the rule and continues the chat. End the turn after posting the card; rebuild the Machine or retry the blocked work when the chat continues. An already allowed host shows Allowed with no action. Do not send the user to the Gateway page or try to change policy from sandbox code.


## Environment setup cards

When a Line, Machine, or Agent needs environment values the user has not saved yet, ask for them with a setup card. Work with names only. Never ask for values in chat, read a `.env`, or put a value in a command, link, or message.

Like a line draft, the card has no stored object or URL. Post one fenced block with the language `islo-env-setup`. The browser validates it with zod and draws the card. A block that does not match exactly stays an ordinary code block, so add nothing else to it.

```islo-env-setup
{"environment": "worker-env", "resource": {"kind": "machine", "name": "worker"}, "keys": ["SERVICE_TOKEN", "STRIPE_KEY"]}
```

- `environment` is the name of a new environment to create, or of an existing one to add values to.
- `resource` is the thing that needs them: `kind` is `line`, `machine`, or `agent`, and `name` is its name.
- `keys` lists 1 to 100 distinct names. List every name the resource needs. You cannot see which are already saved, and you do not need to, because the card handles both cases:
  - If no environment has that name, the form starts a new environment with the name filled in and one empty secret row per listed name.
  - If an environment with that name already exists, it keeps its saved entries and gets an empty secret row only for each listed name it does not have yet.
- Use no other fields. The frontend builds the link to the form, so never write a URL.

Then:

1. Post one block per request. Do not repeat it in a list.
2. Tell the user to press Add values on the card and enter the values privately in the dialog. Saving continues the chat. Wait for the next chat turn. Do not poll and do not create dependent resources meanwhile.
3. When the chat continues, refer to the environment by name. Never read its values to check it. If it is missing or incomplete when used, say so and post a new block for only the missing names.

This works in any chat that renders Markdown blocks, including plain chats outside a Factory run.
