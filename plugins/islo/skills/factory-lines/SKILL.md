---
name: factory-lines
description: Help in Islo chat with Factories, Machines, Agents, Lines, run discovery, onboarding, verification readiness, and chat object links. Load authoring and local-agent references only for those tasks.
---

# Islo in chat

A Factory contains Machines, reusable Agents, and Lines. A Machine is a versioned development setup; each chat or stage works in a sandbox copied from it. A Line connects Agent stages, and its Manager routes their results.

Use the installed `islo schema` and command help for supported capabilities. Inspect relevant resources before proposing work. Agent chat is already authenticated on a Machine: use sandbox tools and app-relative links. Tenant environment/gateway inventory is blocked there; inspect `islo factory machine get NAME` for attached configuration. For the user's own agent or an environment restriction, read [own-agent.md](references/own-agent.md).

## Run work

Read [run-approval.md](references/run-approval.md) for running an existing Line and approval boundaries. Before discovery or checking duplicate work, read [line-run-discovery.md](references/line-run-discovery.md): exact IDs first, bounded targeted search, then one recent fallback. Respect explicit Factory selection and each result's owning Factory.

## Waiting for line runs

Chat normally follows started/contacted runs through platform wakes: confirm the start or ask, end the turn without polling, and resume the original task on wake. Runs started during wake turns are followed within the per-message limit too. Read [wait-for-line-runs.md](references/wait-for-line-runs.md) for that limit, reading results, and the separate own-agent / Line-stage polling flow.

## Design or change automation

For onboarding, read [first-run.md](references/first-run.md). For new or substantial Factory/Line changes, read [factory-design.md](references/factory-design.md), resolve remaining product choices, and present an approved blueprint before writes. Then follow [create-a-line.md](references/create-a-line.md). Before any draft or change, read [line-best-practices.md](references/line-best-practices.md) and its good/bad examples. After completed repeatable work or recurring repair, offer automation once; wait for explicit yes before drafting, then follow blueprint approval. Never repeat an offer already made or declined for that task kind in this chat.

### New-Line capability policy

Build new Lines from Agent stages only. Check `islo schema factory --short` and `islo schema agent`; validate before deploy. If required commands or schema capabilities are absent, report the gap and stop dependent design/deployment. Do not author a Job, consult the Job schema for a fallback, propose implementation workarounds, or ask the user to solve the gap. Leave existing Job stages in place and add no new ones. Only for explicit maintenance of an existing Job or `job.toml`, read [existing-jobs.md](references/existing-jobs.md).

## Connections, links, and questions

Check providers through the [integrations skill](../integrations/SKILL.md#check-connection-status). The [connection gate](references/chat-embeds.md#integration-connect-cards) defines cards and waiting. Follow [chat-embeds.md](references/chat-embeds.md) for Factory-key resolution, object links, draft cards and creation outcomes. Follow [questions.md](references/questions.md) when your instructions allow questions; it owns the request example and delivery checks.

## On-demand references

| Need | Read |
|---|---|
| Verify an existing preview | [remote-verification.md](references/remote-verification.md) |
| Machine operations and readiness | [machines.md](references/machines.md); only the product Machine Author reads its authoring reference |
| Agents, Managers, harness/model selection, Skills, MCP | [agents-and-managers.md](references/agents-and-managers.md) |
| Line manifest, triggers, run inspection | [line-manifest.md](references/line-manifest.md), [triggers.md](references/triggers.md), [run-control-and-debugging.md](references/run-control-and-debugging.md) |
| Tenant Views | [views skill](../views/SKILL.md) |
| Sandbox/snapshot lifecycle, environments, gateway profiles, Knowledge CRUD | [platform skill](../platform/SKILL.md) |

Never copy a bundled example's repository, selector, destination or gateway identity into a new Factory without authorization. The scripts in this skill validate documented CLI commands and examples.
