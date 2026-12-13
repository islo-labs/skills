# Local agent setup and execution context

Read this only for work in the user's own agent, or to diagnose an environment restriction. Agent chat is already authenticated on a Machine; do not install tools or run login flows there.

## Where you are running

This skill runs in two places. Check which one before you run tenant commands or write links.

- **Inside an Islo sandbox**, such as Agent chat or a Line stage. `ISLO_LINE_RUN_ID` is set there. Tenant inventory commands such as `islo environment list` and `islo gateway ls` return `ACCESS_DENIED: Operation is not allowed from inside a sandbox`, so never run them inside a sandbox. Inspect the Machine with `islo factory machine get <name>` instead. Write app-relative links such as `/factories/FACTORY_KEY/lines/LINE_NAME?view=card`; Agent chat draws them as cards.
- **In the user's own agent**, such as Claude Code, Cursor, or Codex on their computer. All `islo` commands work there, including tenant inventory. Write full links such as `https://app.islo.dev/factories/FACTORY_KEY/lines/LINE_NAME`, because cards render only in Agent chat.

An `ACCESS_DENIED` response with that message also means you are inside a sandbox.

Do the work through the CLI rather than sending the user to a button. Follow [run approval](run-approval.md) and [waiting](wait-for-line-runs.md) when starting Lines. Send the user to the UI only for what you cannot do: connecting a provider, entering secret values, and commands blocked where you run.

## Log in before Line creation

Before starting a Line creation workflow, verify that the Islo CLI is logged in with this read-only check:

```bash
islo factory list --output json
```

On success, including an empty array, continue without asking the user to log in. Only for missing or invalid authentication, ask the user to run `islo login` in their local terminal outside a sandbox. Wait for confirmation and recheck before inventory, design, or resource creation. Diagnose other failures without requesting login. Provider connections follow the [connection gate](chat-embeds.md#integration-connect-cards).

