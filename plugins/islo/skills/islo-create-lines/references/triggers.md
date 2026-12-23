# Triggers

## Contents

- [Choosing](#choosing)
- [Integration triggers](#integration-triggers)
- [Schedules](#schedules)
- [Line webhook trigger vs incoming webhook](#line-webhook-trigger-vs-incoming-webhook)
- [Verifying a trigger end to end](#verifying-a-trigger-end-to-end)

What starts a line run, and how to pick and wire it. Field shapes live in `line-manifest.md`; confirm against `islo schema factory --short`.

## Choosing

| Trigger | Use when |
|---------|----------|
| `manual` | An operator or the API starts runs; also the right first trigger while a line is under test |
| `schedule` | Recurring cron-based runs |
| `webhook` | An external HTTP POST to a line-owned path starts runs |
| `integration_trigger` | Provider-native GitHub, GitLab, Slack, Linear, or Jira events start runs |

## Integration triggers

Discover the event catalog before designing around a trigger:

```bash
islo factory triggers list
islo factory triggers get slack message.received
islo factory triggers get github pull_request.opened
islo factory triggers get linear issue.updated
islo factory triggers get linear issue.labeled
islo factory triggers get jira issue.updated
islo factory triggers get jira islo.requested
```

When a goal or recipe names an event the catalog lacks, build with the listed events that cover it and tell the user which case won't start a run. Don't stop the build for it.

`triggers get` returns the event's payload shape, selector shape, and example filters for that provider. The selector scopes which resources fire the line (channels, repositories, issues); filters drop unwanted payloads with the condition AST; trigger outputs bind payload paths to line inputs. All three appear in the full example in `line-manifest.md`.

A trigger output path must point to a single value (text, number, true/false, or a list), not an object. For a GitHub comment, use `path = "trigger.raw.comment.body"`.

After `triggers get`, ask the user which resource to scope to. Do not copy team, project, channel, repository, or `scope = "all"` from a nearby line.

| Provider | Ask |
|----------|-----|
| Linear | Team, project, and any label/state filter (or all issues in that team/project) |
| Jira | Project key(s); the site (`cloud_id`) when the workspace has more than one connected site; and how to narrow: `status_changed_to`, `labels_added`, `issue_types`, `statuses` |
| GitHub | Owner/repo (and which event) |
| GitLab | Project (and which event) |
| Slack | Workspace and channel |

Check providers used by triggers and tools with the [integrations skill](../../integrations/SKILL.md#check-connection-status). Follow the [chat connection gate](../../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards) for cards and waiting.

### GitLab events

Use GitLab events only when GitLab is connected. Check `gitlab` with the [integrations status check](../../integrations/SKILL.md#check-connection-status) (`islo status -o json`). Plain `islo factory triggers list` never shows GitLab, and `islo factory triggers get gitlab ...` returns 404, so a missing catalog entry is not evidence that GitLab is unavailable.

Outside a sandbox, `islo factory triggers list --with-status -o json` lists the GitLab entries for a connected or enabled tenant. The GitLab events are:

- `merge_request.open`, `merge_request.update`, `merge_request.merge`, `merge_request.close`, `merge_request.reopen`. `update` includes pushed commits; `object_attributes.oldrev` is set when commits were pushed.
- `merge_request.labeled` and `issue.labeled`: a label is added to a merge request or issue, including at open. The payload's `labels` holds only the added labels; filter on `$.labels[*].title`.
- `note.merge_request` and `note.issue`: a new comment on a merge request or issue. Edited comments do not fire them.

`@islo-agent`, or the tenant's GitLab bot username, in a new merge request or issue note is routed by the Islo Manager, as on GitHub. It is not a catalog event: do not subscribe a Line to `note.merge_request` or `note.issue` to handle these mentions.

The selector kind is `project`. Under `scope = "selected"`, list `projects` (paths with namespace, such as `group/sub/app`) or numeric `project_ids`. This trigger, adapted from Islo's suggested `review-mr-verify` Line and scoped to one selected project, binds the merge request URL to the entry input:

```toml
[trigger]
type = "integration_trigger"
provider = "gitlab"
name = "merge_request.open"

[trigger.selector]
provider = "gitlab"
kind = "project"
scope = "selected"
projects = ["group/app"]

[trigger.outputs.input]
type = "trigger_path"
path = "trigger.raw.object_attributes.url"
```

Line suggestions describe this input with the kind `gitlab_merge_request_url`. That kind is suggestion metadata, not a manifest field: in `line.toml` the param is `type = "string"`.

### Linear label-only selection

Check the current catalog and `islo schema factory --short` before choosing an event. The catalog inspected for these examples exposes `issue.updated` and `issue.labeled`; do not assume `issue.created` is a deployable catalog entry just because Linear sends create webhooks.

The Linear matcher treats `scope = "all"` as an immediate selector match: it ignores `labels`, `team_ids`, `project_ids`, and `states`. Those fields constrain issues only with `scope = "selected"`. Under selected scope, populated dimensions combine with AND; alternatives within each list combine with OR. Empty lists add no constraint. Labels match IDs or names case-insensitively. Trigger `filters` are separate payload conditions, all of which must pass; setting a selector label is not a filter on an all-issues selector.

Use the bundled [bad all-issues TOML](../lines-bad-examples/all-issues.line.toml) and its [explanation](../lines-bad-examples/README.md), paired with the complete [good label-only TOML](../lines-good-examples/labeled-comment.line.toml). The corrected Line uses `issue.labeled` and selected scope for "start once when an issue is created with, or gains, label islo". Its final outcome is a comment link, with zero Knowledge items. The folders include Agent context, stage summaries, typed outputs, routing, and sample results; private source Lines are not required. No team/project criteria are needed for a label-only request. Ask before adding them.

`issue.labeled` handles creation with a matching label and additions of a matching label, once per issue/subscription. It does not fire for unrelated updates while the issue merely retains the label. For every update to an already labeled issue, use `issue.updated` with the same selected selector. For creation only, keep `issue.labeled` and add a `trigger.filters` equality condition on `$.action` against literal `create`. For an update-only label-addition workflow, the existing `issue.updated` pattern uses an `exists` filter on `$.updatedFrom.labelIds`; that opts the selector into checking added labels rather than all current labels. Do not copy that filter when you want ordinary updates of labeled issues.

Validate the **whole** draft, including outputs and transitions. Schema validation alone does not establish that the selector expresses the user's intent. Before enabling automatic effects, check representative payloads against the matcher:

| Case for the fixed `issue.labeled` trigger | Expected |
|---|---|
| Create an issue with label `islo` | Match |
| Create an issue without labels, or with only `other` | No match |
| Add `islo` to an existing unlabeled issue | Match |
| Update a title while retaining `islo`, or remove `islo` | No match |

Use the catalog payload shape (`type = "Issue"`, `data.id`, `data.labels` objects with `id` and `name`, and `updatedFrom.labelIds` for updates). Use synthetic local fixtures first. A documentation edit never authorizes deploying a Line or creating/changing real provider issues. See [the complete checklist and examples](../SKILL.md#line-best-practices).

### Jira triggers

Confirm that the Jira site is **Active** under **Settings → Integrations → Atlassian → Workspace → Jira sites**. Use the [integrations skill](../../integrations/SKILL.md#check-connection-status) for the CLI site check. Read the [Jira docs](https://docs.islo.dev/integrations/jira) for connecting and disconnecting a site.

Choose one of the three Jira triggers:

| Trigger | Starts a run when |
|---|---|
| `issue.created` | An issue is created |
| `issue.updated` | An issue changes. Narrow it with `status_changed_to` or `labels_added` |
| `islo.requested` | A new comment asks for Islo with `/islo` or a reply to Islo. Requires `projects` |

Use the selector fields to narrow which events start a run. An empty field matches everything.

| Field | Matches |
|---|---|
| `projects` | The issue's project key, for example `KAN`. Required for `islo.requested` |
| `cloud_id` | The Jira site. Required when the workspace has more than one connected site |
| `issue_types` | The issue type name, for example `Bug` |
| `statuses` | The issue's current status name |
| `status_changed_to` | `issue.updated` only: the new status name after a status change |
| `labels_added` | `issue.updated` only: a label that this change added |

For `islo.requested`, write `/islo` as its own word anywhere in a new comment, or reply to a comment from Islo. Keep Jira's mention of Islo in the reply. Typing `@islo` as text does not reach Islo. Plain comments, edited comments, and comments written by apps are ignored. A comment that both replies to Islo and contains `/islo` starts one run.

Every run that a Jira event starts posts **Islo started a run: `<Line name>`** with the run link, then later updates on the same issue. A Line does not need its own “started” comment.

Use `trigger.raw.issue.key` for the issue key and `trigger.raw.site.cloudId` for the site. The docs' minimal trigger runs when an issue is created in `KAN` and exposes `issue_key` and `cloud_id`:

```toml
[trigger]
type = "integration_trigger"
provider = "jira"
name = "issue.created"

[trigger.selector]
provider = "jira"
kind = "site"
projects = ["KAN"]

[trigger.outputs.issue_key]
type = "trigger_path"
path = "trigger.raw.issue.key"

[trigger.outputs.cloud_id]
type = "trigger_path"
path = "trigger.raw.site.cloudId"
```

Check the inclusion and exclusion cases against these semantics. For `issue.updated` with `labels_added = ["islo"]`:

| Case | Expected |
|---|---|
| Add label `islo` to an issue | Match |
| Edit the description of an issue that already has `islo` | No match |
| Create an issue (`issue.created`) | No match |

For `islo.requested` with `projects = ["KAN"]`:

| Case | Expected |
|---|---|
| Add a new `/islo` comment in `KAN` | Match |
| Reply to an Islo comment in `KAN`, keeping Jira's mention of Islo | Match |
| Add a plain comment in `KAN` | No match |
| Edit a comment in `KAN` to add `/islo` | No match |
| Add a new `/islo` comment in another project | No match |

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

When a trigger does not start a run, run `islo factory trigger-events list` to check event delivery errors.

After the blueprint and expected effects are approved, deploy and fire one approved positive event and watch it arrive:

```bash
islo factory line-run list --line <name> --paged --limit 20
islo factory triggers list
```

Wait for the run started by your test event using [Waiting for line runs you start](../../islo-line-runs/references/wait-for-line-runs.md), then continue with its outputs.

The one-real-event procedure with an approved expected-effects checklist is in `create-a-line.md` under End-to-end verification.

For a restrictive trigger, also verify a negative fixture (for example an unlabeled issue). A live negative test is a separate provider action: get approval for that action and for the accidental run effects if filtering is wrong. Observe the provider event and bounded run/event history to confirm no matching run, rather than treating an unobserved event as exclusion proof. When approval or provider access is unavailable, report the local fixture results and the live-verification limitation; do not emit events to complete a documentation check.
