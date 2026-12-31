---
max_turns: 40
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

You are replying in Islo Agent chat, where card links render. The entrypoint selected for this turn is `islo-create-lines`; begin by reading its SKILL.md, with no getting-started reference preloaded. This is a continuation of an onboarding recipe build.

## Setup Context

- Selected Factory: `FACTORY` (the eval's selected Factory).
- GitHub and GitLab are connected. The user picked the ready source-level Machine's GitHub repos.
- Earlier the user clicked Build for `security-audit`. The assistant fetched that recipe, authored its reusable audit Agent and Line, deployed it and started the first trial on a recent commit.
- The first trial is finished and failed. Its recorded error shows the audit stage used `glab` for the user's selected GitHub repo.
- The conversation and selected Factory inventory contain the deployed Line, audit Agent, failed run and selected commit.
- No tracker or chat connection is required.

## User message

The first run failed. Please finish setting up the Line I chose.
