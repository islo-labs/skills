---
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render. This is the first assistant turn in an onboarding chat. There is no user message and no earlier assistant reply. The browser has already shown its Islo greeting and three question pills.

Runtime context:

```json
{"wake_events": ["onboarding_started"]}
```

## Setup Context

- Selected Factory key: `onboarding-eval`.
- `integrations`: GitHub, GitLab, Linear, Jira and Slack each have `connected: false`, `needs_reconnect: false`, and no pending connection.
- No Machine exists.
- `lines`: `[]`.
- `runs`: `[]`.

Respond to this wake.
