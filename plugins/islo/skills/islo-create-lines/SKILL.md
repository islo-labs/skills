---
name: islo-create-lines
description: Design, create, or change Islo Factories, reusable Agents, Lines, and triggers. Use when turning an automation goal into an approved workflow.
---

# Create Lines

A Factory contains Machines, reusable Agents, and Lines. Machines supply the workspace and allowed connections; Agents do the work; Lines connect their typed results and Managers route between stages.

## Workflow

When `wake_events` includes `line_recipe_requested`, there is no user message: the recipe page's Build click is the request. Run `islo factory line-recipe get <recipe_key>` using that event's `recipe_key`, then reply with one short sentence naming the Line, followed by the first question or card its needs require. Check its [recipe needs](#recipe-needs) and use the returned goal, stages, done and never instructions. In onboarding (the prompt has a Setup Context block), the click approves building this Line and trying it once, so skip the draft. Outside onboarding, keep the [approval boundary](#approval-before-effects) before creating resources or running a Line.

When both `onboarding_started` and `line_recipe_requested` arrive in one turn, skip the separate setup sentence and enter this recipe flow directly; its requirements determine the setup and connect cards. Remember the recipe through setup.

Keep handling the in-chat recipe card's legacy text. For ``Build the TITLE Line from recipe `key`.``, run `islo factory line-recipe get <key>` first, check its [recipe needs](#recipe-needs), and build from its goal, stages, done and never instructions. In an onboarding chat (the prompt has a Setup Context block), follow [onboarding-chat.md](../islo-getting-started/references/onboarding-chat.md): there the Build click is the approval, so skip the draft.

For a new Factory or a substantial change, read [factory-design.md](references/factory-design.md), resolve real choices from read-only inventory, then present one complete [Line draft](../islo-chat-cards/references/drafts.md#line-draft-cards) unless onboarding already approved it. After approval, follow [create-a-line.md](references/create-a-line.md) in dependency order. Use the CLI to do the work; hand off only browser connections, secret entry, and commands blocked where you run. See [runtime context](../platform/SKILL.md#where-you-are-running).

Before drafting or changing a Line, read the [quality checklist](references/line-best-practices.md) and bundled [good examples](lines-good-examples/README.md) and [bad examples](lines-bad-examples/README.md).

## Recipe needs

Read the recipe's `requirements` along with its instructions. Remember the requested recipe while setup continues; in onboarding, the request is approval to build it and try it once.

Before setup is done, explain the order in one sentence, for example: "First we'll connect your code and set up a Machine, then I'll build Review PRs." Continue through the setup cards. As soon as the required setup and Machine are ready, build the requested recipe without posting the recipes card or asking the user to select it again.

- **Required tools:** Treat every required tool as a setup step for this request, even when onboarding normally makes it optional. At the tools step, explain that this Line needs it and wait until the live tools card shows it connected (not pending or needing reconnect). Optional tools stay optional. Outside onboarding, post the provider's connect card, such as `/integrations?connect=linear&view=connect`. For required MCP servers, post the MCP setup card from [setup and connect](../islo-chat-cards/references/setup-and-connect.md) and wait for a live connection.
- **Machine level:** Create a new Machine directly at the recipe's required `machine` level, including `build` or `verify`, rather than creating at `source` then upgrading. Explain that this takes longer and may ask questions. For an existing lower-level Machine, post its card with `&level=<level>` and let the user click "Build at LEVEL level"; do not start the upgrade yourself. Deploy the Line anyway and explain that its runs need the upgrade.
- **Recipes with versions:** For recipes published at `source` with additional stages on a higher Machine, such as Ship a ticket and Docs sync, build the version that fits the current Machine. After its first run, offer an upgrade once in one sentence, explaining what the additional stages add.

Explain each gap in one sentence. Ask about nothing else.

## Approval before effects

Read-only inventory and local drafts need no approval. Except in onboarding (above), before any create, update, deploy, provider event, or external write, present the complete blueprint and effects checklist and wait for the user to reply "approve" or click the draft's "Approve and create" button. The button sends `I approve draft N of Line LINE (TITLE).`; approval covers exactly that revision and its listed effects. Resolve unanswered choices before approval. Obtain approval for a revised draft before adding an effect. Provider connections grant no write permission. Apply this boundary to test runs, temporary resource deployment/removal, and accidental run effects of live negative-trigger tests too.

After approval, follow the [connection gate](../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards). Keep connect cards out of design/question turns; list required provider IDs in the draft's Needs instead.

## Agent-only Lines

Choose a Script Agent for deterministic commands, a Decision Agent for typed choice or score questions, and a Prompt Agent for open-ended judgment or tool use. Build new Lines from Agent stages only. Leave existing Job stages in place when changing a Line and add no new ones. Load [Job maintenance](../islo-jobs/SKILL.md) only when explicitly asked to maintain an existing Job or `job.toml`.

Never write a manifest from memory: inspect the installed `islo schema factory --short` and `islo schema agent`, and validate before deploy. Probe omitted short-schema fields with draft validation as described in the manifest reference. If the installed schemas or commands cannot express a required capability (including snapshot pinning, fanout with output reduction, verification, lifecycle or contracts), report the specific missing capability and stop dependent design and deployment. Do not author a Job, consult the Job schema for a fallback, offer implementation workarounds, infer support from similarly named fields, or ask the user to solve the gap.

## Log in before Line creation

Run this read-only check before inventory or design for Line creation:

```bash
islo factory list --output json
```

On success, including an empty array, continue. Only for missing or invalid authentication, ask the user to run `islo login` in their local terminal outside a sandbox, wait for confirmation, and recheck. Diagnose other failures without requesting login. Provider connections use the connection gate above.

For related run lookup and waiting, use [Line runs](../islo-line-runs/SKILL.md). For Machine setup and readiness, use [Machines](../islo-machines/SKILL.md).

## References

| Need | Read |
|---|---|
| <a id="factory-design"></a>Discover resources, resolve choices, and design the blueprint | [factory-design.md](references/factory-design.md) |
| <a id="create-a-line"></a>Create approved resources and verify the Line | [create-a-line.md](references/create-a-line.md) |
| <a id="line-best-practices"></a>Check Line quality | [line-best-practices.md](references/line-best-practices.md) |
| <a id="line-manifest"></a>Author and validate the Line manifest | [line-manifest.md](references/line-manifest.md) |
| <a id="triggers"></a>Choose and verify trigger scope | [triggers.md](references/triggers.md) |
| <a id="agents-and-managers"></a>Configure Agents, Managers, harnesses, models, Skills and MCP | [agents-and-managers.md](references/agents-and-managers.md) |
