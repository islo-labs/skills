# Design a Factory from a goal

Use this workflow for a new Factory or a substantial change to an existing one.

For Line creation, follow the skill's [login check](../SKILL.md#log-in-before-line-creation) before the read-only inventory below. Continue directly when authenticated; request local login only when authentication is missing or invalid.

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

Also inspect tenant environments and gateway profiles. Choose the commands by [where you are running](../../platform/SKILL.md#where-you-are-running):

```bash
islo environment list  # outside a sandbox only
islo gateway ls        # outside a sandbox only
islo factory machine get <name>  # inside a sandbox: attached environment and gateway profile
```

For tenant-wide configuration, link Environments (`/settings/environments`) and Gateway (`/settings/gateway`). Do not read secret values during inventory.

List Agents in the selected Factory and inspect plausible matches with `islo agent get <name>` before proposing a new Agent. Use Factory, Machine, Line, trigger, and model-catalog detail commands only for relevant candidates; check subcommand help on the installed CLI first. `islo factory current` can be inherited from a project or environment and is not proof that the user chose that Factory. Label every item as **observed**, **inferred default**, or **unresolved**. Show Factory scope separately from tenant-scoped environments and gateway profiles; deleting a Factory does not own or delete those tenant resources. Never treat a nearby example or local checkout as authorization to use its repository or selector.

After blueprint approval, check providers with the [integrations skill](../../integrations/SKILL.md#check-connection-status). Follow the [chat connection gate](../../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards) for cards and waiting. A connection does not authorize a provider event.

## Resolve only real choices

Fill every value the request, inventory, Setup Context, selected repos or earlier answers already give; for a team name, use the GitHub organization when known. Ask once in a single batch, as one [question-card request](../../islo-line-runs/references/questions.md) rather than one card per question, for decisions that inventory and the request cannot resolve. Group related identities: which Factory or new name; repositories; trigger scope (for example GitHub owner/repo, Linear team/project, or Slack channel); where results go; allowed writes and provider events; and any cost or time limit. Ask about a Machine, Agent, model, or Manager only if a material product choice cannot be recommended from observed resources. Offer a concrete default and an override where useful. Never ask whether to use an Agent or Job. Do not ask for credentials in chat. If answers change the design, incorporate them before approval.

## Recommend one complete blueprint

Keep this table as the decision checklist. Present the result as a [Line draft card](../../islo-chat-cards/references/drafts.md#line-draft-cards), rather than a long Markdown blueprint. Mark every guess in `assumed`. Decide each area before requesting approval:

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

Describe inputs and outputs by meaning, such as "issue URL in" and "PR URL out." For testing an existing preview, use [remote-verification.md](../../islo-machines/references/remote-verification.md). Follow the [Agent-only capability boundary](../SKILL.md#agent-only-lines). Include a proposed Manager: built-in unless a reusable Prompt Agent is justified.

Follow the [approval boundary](../SKILL.md#approval-before-effects), then the [connection gate](../../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards). Draft revision rendering is specified in the [draft card reference](../../islo-chat-cards/references/drafts.md#line-draft-cards).
