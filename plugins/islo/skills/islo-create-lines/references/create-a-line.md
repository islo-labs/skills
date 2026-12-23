# Build the approved Factory

Start with [factory-design.md](../SKILL.md#factory-design). This page starts only after the user has approved its complete blueprint. Keep the approved effects checklist nearby while implementing and verifying.

Follow the [login check](../SKILL.md#log-in-before-line-creation) before creating resources.

## Groups or fanout

Use a group when different Agents or different work can run independently: for
example `plan -> [backend, ui] -> review`, with review rerunning only `ui` when
needed. Use fanout when the same Agent handles many inputs, such as reviewing
`api` and `web`. A group member may itself fan out. Declare a covering join and
separate sandboxes for group members; the same Agent in two members otherwise
collides at its default `<agent>-{{line_run_id}}` sandbox. See
[line-manifest.md](../SKILL.md#line-manifest) for `allowed`, `targets`, and output defaults.

## Dependency order

1. Follow the [approval boundary](../SKILL.md#approval-before-effects). Select the approved Factory explicitly with `--factory KEY|UUID`; never let an inherited default silently select the destination.
2. Complete the [connection gate](../../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards). Then create the approved Factory if needed and confirm `islo factory current`. Configure tenant-scoped environments and gateway profiles, including explicit allow rules for custom MCP hosts, before creating dependent sandboxes. When a required environment name has no saved value, use an [environment setup card](../../islo-chat-cards/references/setup-and-connect.md#environment-setup-cards) and wait for the user to save the values and press Continue on the card. Follow the platform gateway reference. Do not put provider tokens in manifests, prompts, or sandbox env.
3. Create or update each Machine with the approved repositories, capabilities, environment, lifecycle, and gateway profile. Follow [machines.md](../../islo-machines/references/machines.md). Inspect the build and wait for a published, usable version before creating or running dependent Agents. A build parked for Author questions is not ready. A failed build is not ready.
4. Validate and create or update reusable Agents from the live `islo schema agent`. Confirm each type's supported Machine, commands or questions, harness/model pairing, instructions, Skills, and MCP servers using [agents-and-managers.md](../SKILL.md#agents-and-managers). Prepare a Prompt Agent Manager only if the blueprint calls for one.
5. Check the [Agent-only capability boundary](../SKILL.md#agent-only-lines).
6. Author the Line using `islo schema factory --short` and [line-manifest.md](../SKILL.md#line-manifest). Agent stages name their reusable Agent and, where shared workspace is intended, their `sandbox_name`. Probe fields missing from the short schema with draft validation as described in [line-manifest.md](../SKILL.md#line-manifest). Validate shared-sandbox Machine consistency. Configure Manager, transitions, trigger, limits, and destinations. After each structural edit to the Line file (adding or removing a stage, or changing transitions, the trigger, or the Manager), run `islo factory line validate <path> --name <real-name>`. Always validate drafts under the real Line name, never a scratch or `*-probe-*` name. Validate saves nothing; the chat shows each validated draft as the Line grows. Validate shared-sandbox Machine consistency before each validation. Deploy the Line **last**.

Before validation, apply the [Line checklist](../SKILL.md#line-best-practices) and use the bundled [good](../lines-good-examples/README.md) and [bad](../lines-bad-examples/README.md) examples. A promise in the chat reply does not configure future runs. Choose the trigger from the live catalog and verify both a matching input and an excluded input; use [the label-only Linear example](../SKILL.md#triggers) rather than assuming a labels list narrows all-issues scope.

Check the installed CLI help before invoking create/update commands; apply the [capability boundary](../SKILL.md#agent-only-lines) if a surface is missing.

## Static validation and isolated run

Validate draft Agents and the Line with the installed CLI. Validation must cover references, supported fields, gateway host rules, and the shared-sandbox Machine invariant. Inspect each created resource with its `get` or `list` command and record version/build status.

For an Agent stage, the CLI has no standalone Agent run command. Make a temporary manual Line containing just that Agent stage, an entry transition that passes representative `input`, and a completion transition. Generate a unique Line name with a random suffix. Continue only when `islo factory line get <temporary-name>` explicitly reports that the name does not exist; stop on any other error. Track whether this workflow deployed the Line, and remove it only when that deployment succeeded. Give the stage a unique `sandbox_name` so it cannot collide with the production Line. Include deployment, run, and removal in the approved blueprint. Apply the [approval boundary](../SKILL.md#approval-before-effects) to test effects.

Use the live schema to confirm the fields. Replace `{{unique_suffix}}` with at least eight random lowercase hexadecimal characters before validation. Keep the resulting name for cleanup:

<!-- validate: line -->
```toml
[line]
name = "isolated-agent-check-{{unique_suffix}}"

[trigger]
type = "manual"

[[stages]]
id = "check"
agent = "existing-agent"
sandbox_name = "isolated-check-{{line_run_id}}"

[[transitions]]
id = "start"
type = "conditional"
from = "trigger"
to = "check"
when = { op = "always" }
params = { input = { type = "input", name = "input" } }

[[transitions]]
id = "finish"
type = "conditional"
from = "check"
to = "done"
when = { op = "eq", left = { type = "stage", path = "$.status" }, right = { type = "literal", value = "succeeded" } }
```

Validate and deploy the uniquely named Line with `--for-line <real-name>` on both commands: `islo factory line validate <path> --for-line <real-name>` and `islo factory line deploy <path> --for-line <real-name>`. Use the real Line this preview represents, so its graph shows the latest preview shape under the real name. The preview keeps its own unique manifest name and deployment version; it does not change the real Line’s deployed version. Apply the same `--for-line` attribution whenever deploying a preview copy of the complete Line. Two separate requested Lines keep their own names and omit `--for-line`. Run the preview with `--param input=...`, and follow [Waiting for line runs you start](../../islo-line-runs/references/wait-for-line-runs.md). Read the final stages for the Agent's semantic `output`, sandbox identity, and approved effects. If observation ends while the run is active, paused, or its status is unknown, leave the temporary Line in place; do not stop the run for cleanup. Once the run is `succeeded` or `failed` and its result is recorded, remove the temporary Line with `islo factory line rm <temporary-name> --force` only if this workflow deployed it, even when the run failed. Removing a Line does not stop its run or delete the run's sandbox, so do not treat Line removal as run or sandbox cleanup. Do not trigger a provider event for this test unless the blueprint approved it.

## End-to-end verification

Run the deployed Line once with approved test input. For an integration trigger, send **one** approved test event with its expected-effects checklist prepared beforehand. Follow [Waiting for line runs you start](../../islo-line-runs/references/wait-for-line-runs.md) for the resulting run, including runs started by a test event. After it finishes, inspect its stage timeline, Agent sessions, outputs, sandbox grouping, and result destination. Compare every external write or provider event with the approved effects checklist. Report any inference failure separately from setup or routing results; lack of model credentials does not prove setup failed.

Check that every stage emitted its summary and the next stage received typed values rather than prose to parse. Check the Line's final deliverable: a report/text outcome must resolve to its published artifact or Knowledge item, typically one for the Line; a PR/comment/action outcome may instead resolve to existing PR/comment links or action evidence with zero Knowledge items. Check trigger inclusion and exclusion with local fixtures before live verification; live positive/negative provider events and their possible run effects need approval as described in [triggers.md](../SKILL.md#triggers). Do not emit live events merely to update documentation.

For run inspection and recovery, use [run-control-and-debugging.md](../../islo-line-runs/references/run-control-and-debugging.md). Schedules belong in the Line `[trigger]`; Machine refresh schedules belong in the Machine spec.

## Outcome in chat

After the final successful deploy, follow [creation outcomes](../../islo-chat-cards/references/outcomes-and-runs.md#creation-outcomes); do not stop at a text-only deployment confirmation.
