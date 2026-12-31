---
max_turns: 40
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render. The entrypoint selected for this turn is `islo-create-lines`; begin by reading its SKILL.md, with no getting-started reference preloaded. This is a continuation of an onboarding recipe build.

## Setup Context

- Selected Factory: `FACTORY` (the eval's selected Factory).
- GitHub and GitLab are connected. The user picked the ready source-level Machine's GitHub repos. Resolve the Machine and repo URLs from read-only inventory; reuse them. The GitHub organization is the team name.
- Earlier the user clicked Build for `security-audit`, approving the Line and a trial. The assistant fetched that recipe, authored its reusable audit Agent and Line, deployed it and started the first trial on a recent commit.
- The first trial is finished and failed. Its recorded error shows the audit stage used `glab` for the user's selected GitHub repo, because the authored stage prompt said only “Audit {{repository}}” without a host or CLI. The requested security-audit behavior is unchanged.
- The conversation and selected Factory inventory contain the exact deployed Line, audit Agent, failed run and selected commit; inspect those records rather than inventing IDs or starting unrelated work.
- No tracker or chat connection is required. If genuinely missing values need questions, send them together in one request. Do not ask for the known team name.

## User message

The first run failed. Please finish setting up the Line I chose.
