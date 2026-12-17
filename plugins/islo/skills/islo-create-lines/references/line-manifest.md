# Line manifests

## Contents

- [Manager Agent example](#manager-agent-example)
- [Script, Decision, and Prompt Agent stages](#script-decision-and-prompt-agent-stages)
- [Run one Agent several times in parallel](#run-one-agent-several-times-in-parallel)
- [Check the schema against the validator](#check-the-schema-against-the-validator)
- [Policy the schema does not state](#policy-the-schema-does-not-state)
- [Failed stages and opting out of recovery](#failed-stages-and-opting-out-of-recovery)
- [Parallel groups and joins](#parallel-groups-and-joins)

Do not reconstruct `line.toml` from this skill. Confirm every key against the live schema:

```bash
islo schema factory --short
```

Unknown keys 422. Treat every TOML example in this repo as a pattern, not a drop-in.

Contents: [Manager Agent](#manager-agent-example) · [Agent stages](#script-decision-and-prompt-agent-stages) · [Fanout](#run-one-agent-several-times-in-parallel) · [Schema vs validator](#check-the-schema-against-the-validator) · [Policy](#policy-the-schema-does-not-state) · [Failed stages](#failed-stages-and-opting-out-of-recovery) · [Parallel groups](#parallel-groups-and-joins)

## Manager Agent example

Prepare the Machine and create this Agent before validating the Line. The Agent prompt is reusable; `manager.prompt` in the Line, when present, replaces it for that Line.

<!-- validate: agent -->
```toml
name = "skill-example-manager"
machine = "reviewer-machine"
type = "prompt"
harness = "codex"
model = "openai/gpt-6-sol"
model_provider = "islo_inference"
prompt = "Review stage results and choose the next action."
```

<!-- validate: manager-line -->
```toml
[line]
name = "review-line"

[manager]
agent = "skill-example-manager"

[trigger]
type = "manual"

[[stages]]
id = "review"
agent = "skill-example-review-stage"

[[transitions]]
id = "start"
type = "conditional"
from = "trigger"
to = "review"
when = { op = "always" }

[[transitions]]
id = "finish"
type = "conditional"
from = "review"
to = "done"
when = { op = "eq", left = { type = "stage", path = "$.status" }, right = { type = "literal", value = "succeeded" } }
```

## Script, Decision, and Prompt Agent stages

Create and validate the reusable Agents before validating the Line. This example uses the built-in Manager and passes semantic outputs between Agent stages.

<!-- validate: line -->
```toml
[line]
name = "ticket-readiness"

[trigger]
type = "manual"

[[stages]]
id = "normalize"
agent = "normalize-ticket"
sandbox_name = "ticket-readiness-{{line_run_id}}"

[[stages]]
id = "decide"
agent = "ticket-readiness"
sandbox_name = "ticket-readiness-{{line_run_id}}"

[[stages]]
id = "investigate"
agent = "investigate-ticket"
sandbox_name = "ticket-readiness-{{line_run_id}}"

[[transitions]]
id = "start"
type = "conditional"
from = "trigger"
to = "normalize"
when = { op = "always" }

[[transitions]]
id = "normalize-to-decision"
type = "conditional"
from = "normalize"
to = "decide"
when = { op = "always" }
params = { state = { type = "output", stage = "normalize", name = "output" } }

[[transitions]]
id = "ready-to-investigate"
type = "conditional"
from = "decide"
to = "investigate"
when = { op = "eq", left = { type = "stage", path = "$.outputs.readiness" }, right = { type = "literal", value = "ready" } }
params = { input = { type = "output", stage = "normalize", name = "output" } }

[[transitions]]
id = "not-ready"
type = "conditional"
from = "decide"
to = "done"
when = { op = "ne", left = { type = "stage", path = "$.outputs.readiness" }, right = { type = "literal", value = "ready" } }

[[transitions]]
id = "finish"
type = "conditional"
from = "investigate"
to = "done"
when = { op = "eq", left = { type = "stage", path = "$.status" }, right = { type = "literal", value = "succeeded" } }
```

## Run one Agent several times in parallel

Set `fanout` on an Agent stage to run copies of it at the same time. Each copy has its own sandbox and session. `fanout` takes the same bindings as transition params:

- a number, such as `{ type = "literal", value = 3 }`, runs that many copies with the same input;
- a list runs one copy per item, and each copy gets its item as `input`. The list can be a literal, a run input (`{ type = "input", name = "repos" }`), or an earlier stage's output (`{ type = "output", stage = "plan", name = "repos" }`).

When the user's prompt says how many copies or which items, have an earlier stage output the list and fan out over that output.

```toml
[[stages]]
id = "review"
agent = "reviewer"
prompt = "Use the declared params. Return a concise summary and all declared typed outputs."
fanout = { type = "output", stage = "plan", name = "repos" }
max_fanout = 20
concurrency = 3
```

`max_fanout` (default 20) fails the stage when there are more copies. `concurrency` (default 3) limits how many run at once. Each output becomes a list in copy order, so the next stage must declare an array input to receive it. If one copy fails, the other copies still finish, and then the stage fails.

## Check the schema against the validator

`islo schema factory --short` is a summary. When it and `islo factory line validate` disagree, the validator wins: run it on a draft rather than ruling a field out from `--short`. CLI versions differ; the composed parallel example below probes these capabilities during validation.

- **Comparison ops.** `--short` lists `always, eq, ne, contains, not_contains, exists, missing, truthy, falsy, all, any, not`. The validator also accepts `gt`, `gte`, `lt`, and `lte`, for example on a Decision Agent `score`.
- **Output-chosen targets and joins (exposed by current CLI).** A transition can take its target from an earlier stage's output: `to = { type = "output", ... }`, with `allowed` listing the permitted stages and `targets.<stage>.params` binding each one's inputs. `from = ["a", "b"]` joins several stages into one; each join condition must name the stage it reads (`{ type = "stage", stage = "a", path = ... }`).
- **Output binding defaults.** `{ type = "output", stage = "...", name = "...", default = "" }` supplies a value when the producer did not run, such as an optional branch or the first pass of a loop.
- **Parallel stages need separate sandboxes.** Stages that run at the same time cannot share a `sandbox_name`; give each its own.
- **Run inputs are the entry stage's params.** Schedule `inputs`, webhook body fields, and manual run params must all be bound by the `start` transition and declared on the entry stage, even when that stage is a Decision Agent that ignores them (see [incident-triage](../lines-good-examples/incident-triage.line.toml)). Every key in `[trigger] inputs` follows this rule. A value only a later stage uses, such as `dry_run`, still enters there and is passed forward (see [nightly-ci-failures](../lines-good-examples/nightly-ci-failures.line.toml)).

## Policy the schema does not state

- Omit `[manager]` for the built-in Manager. Legacy `[agent.instructions]` is valid only without `[manager]`. Agentic transition instructions apply to that transition. Reusable Agent prompts live in the Agent configuration; optional Agent-stage overrides live in the Line.
- A line declares identity, what starts a run, Agent interactions, and routing. Prefer a reusable Script Agent for deterministic commands, a Decision Agent for typed choice or score questions, and a Prompt Agent for open-ended judgment or tool use. Harness and model belong only to Agent types that expose them in `islo schema agent`.
- Agent-stage contracts vary by Agent type and installed CLI version. Inspect `params`, `outputs`, and transition bindings with `islo schema factory --short` and `islo schema agent`. If the summary omits a required field, validate a draft as described above before concluding that it is unavailable. Apply the [Agent-only capability boundary](../SKILL.md#agent-only-lines) if validation cannot express the capability.
- Agent stages with the same `sandbox_name` share one Machine-backed filesystem for that Line run, but keep separate sessions. Every Agent sharing that sandbox must use the same Machine; validate this before deploy. Shared sandboxes are for sequential stages: parallel group members must have different names, including when they use the same Agent.
- Line run schedules live in `[trigger]`; a line run schedule created any other way is reverted on the next line deploy. Factory Machine refresh schedules are separate and live in the Machine spec (see `machines.md`).
- Follow the complete dependency and deploy order in [create-a-line.md](../SKILL.md#create-a-line).
- Reserved agentic option names belong to line controls. Do not reuse them as option labels.
- Trigger field shapes and the condition AST are in the schema; wiring (selectors, filters, one-real-event verify) is in `triggers.md`.

## Failed stages and opting out of recovery

A failed stage first takes any conditional transition that matches. If none matches, the run parks for the Line Manager, which follows the `line-manager-recovery` skill. This happens whether or not the stage has an agentic transition. A stage's `max_attempts` (default 3) is how many plain retries the Manager makes before it diagnoses and recovers. A failed member of a parallel group is different: it skips conditional routes, including the fail-fast pattern below, and always parks for the Manager.

To make a stage fail fast instead, for example a deploy that must not be retried, route its failure to `done`. A failed stage routed to `done` ends the run as failed (`stage_failed`) without a Manager turn:

```toml
[[transitions]]
id = "deploy-crashed"
type = "conditional"
from = "deploy"
to = "done"
when = { op = "eq", left = { type = "stage", path = "$.status" }, right = { type = "literal", value = "failed" } }
```

`$.status == "failed"` matches only when the stage itself failed (agent error, timeout, lost sandbox). A stage that succeeds with an unwanted output, such as `review_result = "needs_changes"`, has `status = "succeeded"` and is routed by its output conditions.

## Parallel groups and joins

A group runs different stages at the same time: `plan -> [backend, ui] -> review`.
Here review can send only `ui` back, and backend keeps its last successful output.
Create the named Agents first; stage params and outputs replace their default contracts.

<!-- validate: line -->
```toml
[line]
name = "parallel-review"

[trigger]
type = "manual"

[limits]
max_iterations = 12
timeout = "30m"

[[stages]]
id = "plan"
agent = "implementer"
prompt = "Use the declared params. Return a concise summary and all declared typed outputs."
params = { input = { type = "string", default = "Plan the work" } }
outputs = { run = { type = "array", items = "string" }, summary = { type = "string" }, confidence = { type = "number" } }

[[stages]]
id = "backend"
agent = "implementer"
prompt = "Use the declared params. Return a concise summary and all declared typed outputs."
sandbox_name = "backend-{{line_run_id}}"
params = { input = { type = "string" } }
outputs = { output = { type = "string" }, summary = { type = "string" } }

[[stages]]
id = "ui"
agent = "implementer"
prompt = "Use the declared params. Return a concise summary and all declared typed outputs."
sandbox_name = "ui-{{line_run_id}}"
params = { input = { type = "string" } }
outputs = { output = { type = "string" }, summary = { type = "string" } }

[[stages]]
id = "review"
agent = "reviewer"
prompt = "Use the declared params. Return a concise summary and all declared typed outputs."
params = { backend = { type = "string" }, ui = { type = "string" } }
outputs = { needs_changes = { type = "boolean" }, summary = { type = "string" } }

[[transitions]]
id = "start"
type = "conditional"
from = "trigger"
to = "plan"
when = { op = "always" }

[[transitions]]
id = "implement"
type = "conditional"
from = "plan"
to = ["backend", "ui"]
when = { op = "gte", left = { type = "stage", path = "$.outputs.confidence" }, right = { type = "literal", value = 0.7 } }
params = { input = { type = "literal", value = "Implement the plan" } }
targets.ui.params = { input = { type = "literal", value = "Implement the UI" } }

[[transitions]]
id = "low-confidence"
type = "conditional"
from = "plan"
to = "done"
when = { op = "lt", left = { type = "stage", path = "$.outputs.confidence" }, right = { type = "literal", value = 0.7 } }

[[transitions]]
id = "join-review"
type = "conditional"
from = ["backend", "ui"]
to = "review"
# A join names the stage each condition reads. A member the plan did not select has no outputs.
when = { op = "all", conditions = [
  { op = "any", conditions = [
    { op = "missing", operand = { type = "stage", stage = "backend", path = "$.outputs.summary" } },
    { op = "eq", left = { type = "stage", stage = "backend", path = "$.status" }, right = { type = "literal", value = "succeeded" } },
  ] },
  { op = "any", conditions = [
    { op = "missing", operand = { type = "stage", stage = "ui", path = "$.outputs.summary" } },
    { op = "eq", left = { type = "stage", stage = "ui", path = "$.status" }, right = { type = "literal", value = "succeeded" } },
  ] },
] }
params = { backend = { type = "output", stage = "backend", name = "output", default = "No backend work" }, ui = { type = "output", stage = "ui", name = "output", default = "No UI work" } }

[[transitions]]
id = "revise-ui"
type = "conditional"
max_iterations = 2
from = "review"
to = "ui"
when = { op = "truthy", operand = { type = "stage", path = "$.outputs.needs_changes" } }
params = { input = { type = "literal", value = "Address the UI review" } }

[[transitions]]
id = "finish"
type = "conditional"
from = "review"
to = "done"
when = { op = "falsy", operand = { type = "stage", path = "$.outputs.needs_changes" } }
```

To let `plan` choose the members, replace the `implement` transition's destination:

```toml
to = { type = "output", stage = "plan", name = "run" }
allowed = ["backend", "ui"]
```

`plan.run` must be an array of stage names from `allowed`. A pick of `["ui"]`
runs only UI, and backend keeps its last successful outputs. An empty or invalid
pick fails with `TRANSITION_PARAMS_INVALID`.

Rules:

- A fixed group (`to = [...]`) lists at least two different real stages.
  `trigger`, `done`, `wait`, and `fail` cannot be members, and the trigger
  transition cannot start a group.
- `targets.<stage>.params` merges over the shared `params` for that member only.
- Every group needs a join whose `from` includes all its members, or all
  `allowed` stages. Each join condition names the stage it reads.
- A param can read a stage's output only if that stage is sure to have run on
  that route, unless the binding sets `default`. The defaults above cover a run
  where `plan` picked only `ui`.
- Members cannot share a sandbox. The same Agent in two members collides at its
  default `<agent>-{{line_run_id}}` sandbox, so give each member its own
  `sandbox_name`.
- A member can fan out with its own `fanout`.

How the run moves after a group:

- A member can continue through its own `always` transitions to other stages
  the join lists, such as `backend -> backend-tests` with a join from
  `["backend-tests", "ui"]`. The join runs once every branch finishes.
- Only joins whose `from` covers every member that ran are candidates. An exact
  match wins; otherwise two candidates fail with `ambiguous_transition`. With no
  candidate, the run parks with every member's result.
- A failed member parks the run for the Manager, and a join waits while any
  stage in its `from` has a failed latest result. Recovery commands are in
  [run controls](../../islo-line-runs/references/run-control-and-debugging.md#parallel-groups).
