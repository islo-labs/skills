# Design a Factory from a goal

Use this workflow for a new Factory or a substantial change to an existing one. The user's outcome and approved effects drive the design; do not ask them to select a Job or understand a Job manifest.

In the user's own agent, use the [local authentication check](own-agent.md#log-in-before-line-creation) first. Agent chat is already authenticated.

## Read-only inventory

Read the request for the goal, done condition, repositories, trigger, result destination, and any approved external side effects. Inspect the selected Factory and tenant before asking anything:

```bash
islo factory current
islo factory list
islo factory machine list
islo agent list
islo factory line list
islo factory triggers list
islo schema factory --short
islo schema agent
```

For tenant environment/gateway inventory, follow [execution context](own-agent.md#where-you-are-running); sandbox chat inspects the relevant Machine and links Settings for tenant-wide configuration. Do not read secret values.

List Agents in the selected Factory and inspect plausible matches with `islo agent get <name>` before proposing a new Agent. Use Factory, Machine, Line, trigger, and model-catalog detail commands only for relevant candidates; check subcommand help on the installed CLI first. `islo factory current` can be inherited from a project or environment and is not proof that the user chose that Factory. Label every item as **observed**, **inferred default**, or **unresolved**. Show Factory scope separately from tenant-scoped environments and gateway profiles; deleting a Factory does not own or delete those tenant resources. Never treat a nearby example or local checkout as authorization to use its repository or selector.

## Resolve only real choices

Ask once in a single batch for decisions that inventory and the request cannot resolve. Group related identities: which Factory or new name; repositories; trigger scope (for example GitHub owner/repo, Linear team/project, or Slack channel); where results go; allowed writes and provider events; and any cost or time limit. Ask about a Machine, Agent, model, or Manager only if a material product choice cannot be recommended from observed resources. Offer a concrete default and an override where useful. Never ask whether to use an Agent or Job. Do not ask for credentials in chat. If answers change the design, incorporate them before approval.

## Recommend one complete blueprint

Keep this table as the decision checklist. Present the result as a [Line draft card](chat-embeds.md#line-draft-cards), rather than a long Markdown blueprint. Mark every guess in `assumed`. Decide each area before requesting approval:

| Area | What to show |
|---|---|
| Outcome | Goal, done condition, acceptance checks, and allowed external effects |
| Factory | Existing key or proposed new name; what is reused and created |
| Machines | Each Machine's repositories, environment, capabilities, size/lifecycle, gateway profile, build/readiness, and ownership |
| Agents | Each reusable Agent's type and reason: Script for deterministic commands, Decision for typed choice/score questions, or Prompt for open-ended judgment/tool use; include only the type-specific Machine, commands, model, instructions, Skills, and MCP details exposed by the live schema |
| Line | Trigger and selector, each stage id mapped to its named reusable Agent and Agent type, Manager, transition graph, per-stage semantic inputs and outputs, shared-sandbox groups, limits, and result destinations |
| Needs | Required provider names only; gateway host/auth rules and any tenant-scoped environment/profile changes |
| Verification | Resource checks, one stage in isolation, one end-to-end run, and expected effects checklist |

Map Outcome to the title, description, and You get; Factory to Runs on; Machines, Agents, and Needs to Runs on, Steps, Needs, and Details; and Line to Starts when, Steps, Manager, and the failure line. Put every external write, including externally writing test runs, in `you_get.writes`. A test run without an external effect needs no mention.

For Agents with the same `sandbox_name` in one Line run, explain that they share one Machine-backed filesystem but have separate sessions. Every Agent in a shared-sandbox group must use the **same Machine**. Different `sandbox_name` values create workspace boundaries; pass results through Line outputs or an approved external artifact instead of assuming files cross the boundary. Include failure and retry paths in the graph when relevant.

Describe inputs and outputs by meaning, such as "issue URL in" and "PR URL out." For testing an existing preview, use [remote-verification.md](remote-verification.md). Follow the [new-Line capability policy](../SKILL.md#new-line-capability-policy) and use only contracts exposed by the installed Agent and Factory schemas. Include a proposed Manager: built-in unless a reusable Prompt Agent is justified.

After the complete draft card, wait for the user to write "approve" before creating or changing any resource, deploying, sending a provider event, or writing externally. Read-only inventory and local draft files are allowed. On a change request, answer in one sentence and post a full new card with `draft` + 1 and all changed paths in `updated`; never edit or repeat the old draft. If a requested effect was not included, obtain "approve" for the revised card before doing it. Then follow the canonical [integration connection gate](chat-embeds.md#integration-connect-cards) before creating the approved resources.
