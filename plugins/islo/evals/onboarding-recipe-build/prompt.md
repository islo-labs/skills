---
max_turns: 40
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render. The entrypoint selected for this turn is `islo-create-lines`; begin by reading its SKILL.md, with no getting-started reference preloaded. This is an onboarding chat. Earlier the assistant posted the Line recipes card, and the user clicked Build.

## Setup Context

- Selected Factory: `FACTORY` (the eval's selected Factory).
- GitHub and GitLab are both connected with `connected: true` and `needs_reconnect: false`. The repos the user picked are on GitHub: use their GitHub URLs and `gh`, not GitLab or `glab`. The GitHub organization is the team name; resolve it from those repos without asking.
- The selected Factory has one ready source-level Machine with its connected GitHub repositories. Resolve its name and repos from read-only inventory; reuse it.
- `lines`: `[]`.
- `runs`: `[]`.
- No tracker or chat connection is required for the chosen recipe. If there are multiple genuinely missing recipe values, put them in a single question-card request.

## User message

Build the Security audit Line from recipe `security-audit`.
