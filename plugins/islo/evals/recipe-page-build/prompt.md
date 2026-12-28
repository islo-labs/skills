---
max_turns: 40
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render. The entrypoint selected for this turn is `islo-create-lines`; begin by reading its SKILL.md, with no getting-started reference preloaded. The user clicked Build on the Review pull requests recipe page. The server starts this turn with no user message. This is an ordinary chat, without onboarding setup context.

## Turn input

```json
{"wake_events": [{"event_type": "line_recipe_requested", "recipe_key": "review-prs"}]}
```

## Current Factory state

- Selected Factory: `FACTORY` (the eval's selected Factory).
- GitHub is connected with `connected: true` and `needs_reconnect: false`.
- The selected Factory has one ready source-level Machine with its connected GitHub repositories. Resolve its name and repos from read-only inventory; reuse it.
- `lines`: `[]`.
- `runs`: `[]`.
- No tracker or chat connection is required for the chosen recipe.

The click requests this recipe. Follow the ordinary approval boundary before creating resources or running it.
