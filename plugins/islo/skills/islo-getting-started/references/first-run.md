# Get to a first successful run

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
2. If no Machine exists, connect the needed providers and create a Machine at `source`, the default level. Wait for its source version to publish; do not recreate an existing Machine.
3. With a ready Machine and no Lines, read recipes with `islo factory recipe list -o json`. Offer one or two recipes that fit the user's goal and connected tools. Match `requirements`: code means GitHub or GitLab, tickets means Linear or Jira, and chat means Slack; distinguish required tools from optional ones. Check the published Machine level and required MCP slots. With no stated goal, offer `review-prs` first when it is available and fits. If the catalog is empty or that key is absent, use the recipes actually returned or the custom path below.
4. Fetch the chosen recipe with `islo factory recipe get <key>`. Read its goal, stages, done and never instructions. Fill the blanks from the Setup Context, the repo's rule files and the user. For a missing MCP server, use the [MCP setup card](../../islo-chat-cards/references/setup-and-connect.md#mcp-setup-cards) and resume after it is ready. List Agent MCP requirements in the draft too. When no recipe fits, use [create Lines](../../islo-create-lines/SKILL.md) to create reusable Agents and connect them in a custom Line with an input and done condition.
5. Show a short [Line draft](../../islo-chat-cards/references/drafts.md#line-draft-cards): the trigger, repos, stages, what it posts, and **"this turns on now"**. Keep the Line multi-stage. Include its first real run and external effects in the draft. Wait for a yes to that draft, following the [approval boundary](../../islo-create-lines/SKILL.md#approval-before-effects); approval covers only the listed effects.
6. Build the approved Line with [create Lines](../../islo-create-lines/SKILL.md): create reusable Agents with `islo agent create`, then run `islo factory line validate`, `islo factory line deploy --dry-run` and `islo factory line deploy` in order. Recipes describe what the Line does; author the manifest using the installed schemas and the create-Lines guidance.
7. Run the deployed Line once on one real item, such as the latest open PR or ticket, and report the result. Read the Line's input definitions and known values: if all required inputs are filled, or all unfilled inputs are optional, run without asking for more input. Otherwise ask for the one missing required item. Name the run's effects and follow the approval boundary; do not repeat an approval already given for those effects.

Read recipes through the API and CLI. Postgres is their only home; do not copy recipe files into a repo. These commands do not need a Factory selection:

```bash
islo factory recipe list -o json
islo factory recipe get <key>
islo factory recipe get <key> --version <version-number>
```

Read the latest recipe for a new Line. Build and deploy in the confirmed Factory, then run the deployed Line by its manifest name:

```bash
islo factory line run <line-name> --param KEY=VALUE --factory <key-or-uuid>
```

Pass known input values with `--param`; omit it when no input is needed. Then follow [waiting](../../islo-line-runs/references/wait-for-line-runs.md), read outputs, and report the result and any PR. Relay run questions and the user's answers. Deployment alone does not complete the first run.

Customers' agents follow recipes with the customer's credentials. No Line publishes recipes on its own. Only Islo staff may publish through `islo api /admin/recipes/<key> -X PUT --input recipe.json`, in that staff member's session and after that person approves the change.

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
