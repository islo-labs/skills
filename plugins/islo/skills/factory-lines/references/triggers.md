# Triggers

What starts a line run, and how to pick and wire it. Field shapes live in `line-manifest.md`; confirm against `islo schema factory --short`.

## Choosing

| Trigger | Use when |
|---------|----------|
| `manual` | An operator or the API starts runs; also the right first trigger while a line is under test |
| `schedule` | Recurring cron-based runs |
| `webhook` | An external HTTP POST to a line-owned path starts runs |
| `integration_trigger` | Provider-native GitHub, Slack, or Linear events start runs |

## Integration triggers

Discover the event catalog before designing around a trigger:

```bash
islo factory triggers list
islo factory triggers get slack message.received
islo factory triggers get github pull_request.opened
islo factory triggers get linear issue.updated
islo factory triggers get linear issue.labeled
```

`triggers get` returns the event's payload shape, selector shape, and example filters for that provider. The selector scopes which resources fire the line (channels, repositories, issues); filters drop unwanted payloads with the condition AST; trigger outputs bind payload paths to line inputs. All three appear in the full example in `line-manifest.md`.

After `triggers get`, ask the user which resource to scope to. Do not copy team, project, channel, repository, or `scope = "all"` from a nearby line.

| Provider | Ask |
|----------|-----|
| Linear | Team, project, and any label/state filter (or all issues in that team/project) |
| GitHub | Owner/repo (and which event) |
| Slack | Workspace and channel |

Check providers used by triggers and tools with the [integrations skill](../../integrations/SKILL.md#check-connection-status). Follow the [chat connection gate](chat-embeds.md#integration-connect-cards) for cards and waiting.

### Linear label-only selection

Check the current catalog and `islo schema factory --short` before choosing an event. The catalog inspected for these examples exposes `issue.updated` and `issue.labeled`; do not assume `issue.created` is a deployable catalog entry just because Linear sends create webhooks.

For new Linear label-trigger Lines, author label conditions in `trigger.filters`. Use `contains` with a trigger operand on `$.data.labels[*].name` and a literal target label; use `$.data.labels[*].id` with a literal label ID when the request identifies an ID. Label comparisons are case-insensitive. A label-only trigger needs no team/project/state criteria and can use `scope = "all"`: scope never bypasses label conditions.

The complete [good label-only TOML](../lines-good-examples/labeled-comment.line.toml) starts once when an issue is created with, or gains, label `islo`. Its trigger is:

```toml
[trigger]
type = "integration_trigger"
provider = "linear"
name = "issue.labeled"

[trigger.selector]
provider = "linear"
kind = "issue"
scope = "all"

[[trigger.filters]]
op = "contains"
left = { type = "trigger", path = "$.data.labels[*].name" }
right = { type = "literal", value = "islo" }
```

All top-level filters must pass (AND). To accept multiple labels as alternatives, **replace** that single label filter with one `any` condition; do not append multiple top-level label filters unless all are required. For example, match either name `islo` or ID `label-build-id`:

```toml
[[trigger.filters]]
op = "any"
conditions = [
  { op = "contains", left = { type = "trigger", path = "$.data.labels[*].name" }, right = { type = "literal", value = "islo" } },
  { op = "contains", left = { type = "trigger", path = "$.data.labels[*].id" }, right = { type = "literal", value = "label-build-id" } },
]
```

`issue.labeled` handles creation with a matching label and additions of a matching label, once per issue/subscription. On updates it evaluates label conditions against **newly added labels**, so adding an unrelated label while retaining the target does not match. Outputs still use the original webhook payload.

For every update to an already labeled issue, use `issue.updated` with the same label filter and no label-change guard: labels then mean the issue's current labels. For **update-only label additions**, use `issue.updated`, retain the label filter, and append:

```toml
[[trigger.filters]]
op = "exists"
operand = { type = "trigger", path = "$.updatedFrom.labelIds" }
```

This guard projects newly added labels before evaluating both label filters and legacy label criteria. Do not copy it when ordinary updates of already labeled issues should match. For creation only, use `issue.labeled` and append an `eq` filter comparing trigger path `$.action` with literal `create`.

Legacy `selector.labels` remains accepted inbound on manifests and stored subscriptions, with either selected or all scope. Parsing, deployment and matching do not convert it into filters or rewrite scope. Alternatives in that list match names or IDs case-insensitively (OR); if explicit filters are also present, the legacy label constraint and every filter must pass (AND). Keep old manifests compatible, but generate new label-trigger Lines in the filter form above.

Remaining Linear `team_ids`, `project_ids` and `states` require `scope = "selected"` when non-empty; deploying them with `scope = "all"` is rejected. Populated selector dimensions combine with AND and alternatives inside a list with OR; empty lists add no constraint. Stored criteria are still enforced regardless of scope. Sentry `projects` and `project_ids` follow the same selected-scope deployment rule and stored-criteria enforcement. Do not add a team/project restriction to a label-only request without the user's approval.

The [bad all-issues TOML](../lines-bad-examples/all-issues.line.toml) omits a label condition entirely and uses `issue.updated`; it admits unlabeled issues and ordinary updates. Its [explanation](../lines-bad-examples/README.md) pairs it with the filter-based good example. Only the trigger sections differ in this discussion; the bundled Agent context, summaries, typed outputs, routing and comment-link outcome remain as documented.

Validate the **whole** draft, including outputs and transitions. Schema validation alone does not establish that the selector expresses the user's intent. Before enabling automatic effects, check representative payloads against the matcher:

| Case for the fixed `issue.labeled` trigger | Expected |
|---|---|
| Create an issue with label `islo` | Match |
| Create an issue without labels, or with only `other` | No match |
| Add `islo` to an existing unlabeled issue | Match |
| Update a title while retaining `islo`, or remove `islo` | No match |

Use the catalog payload shape (`type = "Issue"`, `data.id`, `data.labels` objects with `id` and `name`, and `updatedFrom.labelIds` for updates). Use synthetic local fixtures first. A documentation edit never authorizes deploying a Line or creating/changing real provider issues. See [the complete checklist and examples](line-best-practices.md).

## Schedules

A scheduled line declares cron and timezone in the manifest `[trigger]` and nowhere else:

```toml
[trigger]
type = "schedule"
cron = "0 7 * * *"
timezone = "UTC"
```

The manifest is the source of truth. A schedule created or edited outside it is reverted by the next line deploy, so treat "schedule reverted" as the symptom of exactly this mistake.

## Line webhook trigger vs incoming webhook

Two different products:

| | Line webhook trigger | Incoming webhook |
|--|---------------------|------------------|
| Setup | `[trigger] type = "webhook"` in line.toml | `islo webhook incoming create` |
| Target | Starts a line run | Sandbox lifecycle or a single job |
| Use when | Multi-stage orchestration | Simple event to sandbox or job |

Incoming webhooks are covered in the platform skill. For anything multi-stage, use a line trigger.

## Verifying a trigger end to end

After the blueprint and expected effects are approved, deploy and fire one approved positive event and watch it arrive:

```bash
islo factory line-run list --line <name> --paged --limit 20
islo factory triggers list
```

Wait for the run started by your test event using [Waiting for line runs you start](wait-for-line-runs.md), then continue with its outputs.

The one-real-event procedure with an approved expected-effects checklist is in `create-a-line.md` under End-to-end verification.

For a restrictive trigger, also verify a negative fixture (for example an unlabeled issue). A live negative test is a separate provider action: get approval for that action and for the accidental run effects if filtering is wrong. Observe the provider event and bounded run/event history to confirm no matching run, rather than treating an unobserved event as exclusion proof. When approval or provider access is unavailable, report the local fixture results and the live-verification limitation; do not emit events to complete a documentation check.
