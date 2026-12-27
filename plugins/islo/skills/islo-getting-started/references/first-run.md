# Get to a first successful run

A `line_recipe_requested` wake event is a recipe page Build request without a user message. Fetch its `recipe_key` with `islo factory line-recipe get <recipe_key>` and enter the [recipe flow](../../islo-create-lines/SKILL.md#workflow). When it arrives with `onboarding_started`, skip the separate setup sentence: name the Line in one short sentence and post its first needed question or card. Its requirements drive connections and Machine setup. In onboarding the click approves building and one trial run, so skip the draft; outside onboarding keep the existing approval boundary. Continue to accept legacy in-chat Build text.

## Find the user's current step

Reuse an existing Machine; never recreate it because the conversation or sandbox restarted. Follow any already-started run, including a completed or failed run; never restart it as part of resuming onboarding. Report its status and result or next step.

Inspect the selected Factory with read-only commands before recommending setup, unless a Setup Context block already gives what you need. Follow the [login check](../../islo-create-lines/SKILL.md#log-in-before-line-creation) if Line creation is needed. Confirm the intended Factory rather than assuming the chat's inherited default is correct.

```bash
islo factory current --factory <key-or-uuid> --output json
islo factory machine list --factory <key-or-uuid> --output json
islo agent list --factory <key-or-uuid> --output json
islo factory line list --factory <key-or-uuid> --output json
islo factory line-run list --paged --limit 20 --factory <key-or-uuid> --output json
islo factory line get <line-name> --factory <key-or-uuid> --output json
islo factory machine get <machine-name> --factory <key-or-uuid> --output json
```

Inspect only relevant Lines and Machines. Check provider status with the [integrations skill](../../integrations/SKILL.md#check-connection-status). Treat inventory failures as unknown. Follow [bounded run discovery](../../islo-line-runs/references/line-run-discovery.md) before claiming a Line has never run.

Name the observed step and offer to do **one** next action yourself:

1. If a Line run is already active, including one started from an onboarding card, report it with its run card and follow its progress. Do not start another run.
2. If no Machine exists, connect the needed providers and create a Machine at the requested recipe's required level, or `source` when no recipe is requested. Wait for its source version to publish; do not recreate an existing Machine.
3. With a ready Machine, no Lines and no pending recipe request in an onboarding chat, post one invitation sentence and [Line recipes](/factories/FACTORY_KEY/recipes?view=cards). Don't list or suggest Lines in text. A card message or a typed Line idea is approval to build that Line and try it once; don't show a draft or ask again. Outside onboarding, read recipes with `islo factory line-recipe list -o json` and offer one or two that fit the user's goal and connected tools. Match required tools, MCP slots, webhooks and the published Machine level; optional tools are not prerequisites.
4. Fetch a chosen recipe with `islo factory line-recipe get <key>`. Check its [recipe needs](../../islo-create-lines/SKILL.md#recipe-needs), then read its goal, stages, done and never instructions. Fill the blanks from the Setup Context, the repo's rule files and the user. For a typed idea, use [create Lines](../../islo-create-lines/SKILL.md) to create reusable Agents and connect them in a custom Line with an input and done condition.
5. In onboarding, the card request or typed idea replaces the draft-and-wait step in the create-Lines guidance. Outside onboarding, follow its [approval boundary](../../islo-create-lines/SKILL.md#approval-before-effects) before creating resources or running a Line.
6. Build with [create Lines](../../islo-create-lines/SKILL.md): create reusable Agents with `islo agent create`, then run `islo factory line validate`, `islo factory line deploy --dry-run` and `islo factory line deploy` in order. Recipes describe what the Line does; author the manifest using the installed schemas and the create-Lines guidance.
7. Say in one sentence what the Line does. Pick one of the user's recent items it fits, such as a PR, ticket or commit. Run it once on that item and report the result.

These commands do not need a Factory selection:

```bash
islo factory line-recipe list -o json
islo factory line-recipe get <key>
```

Read the latest recipe for a new Line. Build and deploy in the confirmed Factory, then run the deployed Line by its manifest name:

```bash
islo factory line run <line-name> --param KEY=VALUE --factory <key-or-uuid>
```

Pass known input values with `--param`; omit it when no input is needed. Then follow [waiting](../../islo-line-runs/references/wait-for-line-runs.md), read outputs, and report the result and any PR. Relay run questions and the user's answers. Deployment alone does not complete the first run.

Show objects with [chat links](../../islo-chat-cards/SKILL.md), following its runtime context and Factory-key resolution rules. Show an existing active run with its run card, including a run started from onboarding's runs pill.

Hand a step to the user only when you cannot do it: [connecting a provider or entering secrets](../../islo-chat-cards/references/setup-and-connect.md) in Agent chat, linking `https://app.islo.dev/settings/integrations?connect=PROVIDER` to connect a provider in the user's own agent, or a command blocked where you run. Create approved resources yourself.

## What Machine levels let your Lines do

Inspect the Machine's level and latest build before answering "can my Lines do full verification?" A source checkout alone does not establish test or runtime readiness.

| Machine level | What it prepares for your Lines |
|---|---|
| `source` | Repository checkouts for editing code and opening PRs. Builds, tests, and a running app are not prepared at this level. |
| `build` | Adds the toolchain and build setup so Agents can build and run the repository's tests on the Machine. Build-level Machine verification runs install, build, and the test entrypoints. |
| `verify` | Adds runtime setup, startup, health checks, and verification targets so Agents can start the app and check it end to end. |

Offer an upgrade only when a Line needs it: `build` for tests, `verify` for end-to-end checks. Post the observed Machine's [card](../../islo-chat-cards/references/resources.md#supported-views) with the desired `level`, such as `/factories/FACTORY_KEY/machines/MACHINE_NAME?view=card&level=verify`, and let the user click Build, Rebuild, or "Build at LEVEL level". Use the current level for a rebuild. Do not start a build from the CLI unless asked in text. Published versions remain in use until the upgrade publishes; a chosen level does not prove a PR passes.

For an app deployed elsewhere, use the [remote controller pattern](../../islo-machines/references/remote-verification.md). Machine level does not grant network access or credentials. See [Machines](../../islo-machines/references/machines.md) for operations and readiness contracts.
