# Good Line examples

These bundled TOMLs are complete Line shapes with explicit prompts, typed inputs/outputs, and routing. They are adapted from Lines that run in production, including PR review, planning, issue triage, CI optimization, nightly test failures, and feature delivery, with those Lines' flaws corrected. No access to those private Lines or the Islo tenant is needed: all relevant instructions are here.

## Catalog

Start from the use case. Pick the closest row, then copy only the pattern you need. Every file's header lists its use case, level, final deliverable, and what it teaches. `scripts/validate_line_examples.py` enforces that header and the structural rules below.

| Use case | File | Level | Trigger | Writes | Pattern it teaches |
|---|---|---|---|---|---|
| Review a PR when a label is added | [pr-review-on-label.line.toml](pr-review-on-label.line.toml) | starter | GitHub `pull_request.labeled` + label filter | 1 PR review | single stage, typed trigger outputs, verdict enum |
| Triage a labeled Linear issue | [labeled-comment.line.toml](labeled-comment.line.toml) | starter | Linear `issue.labeled`, selected scope | 1 comment | label-only intake |
| Research a question and publish a report | [final-report.line.toml](final-report.line.toml) | starter | manual | 1 Knowledge item | prompt chain, one owning publish stage |
| Implement a task and review the PRs | [pr-comment.line.toml](pr-comment.line.toml) | intermediate | manual | PRs + comments | array handoff, status-gated transition |
| File issues for last night's CI failures | [nightly-ci-failures.line.toml](nightly-ci-failures.line.toml) | intermediate | schedule + entry `inputs` | 0–5 issues | no-op skip, `dry_run` input, fanout over a list |
| Fix docs and examples that drifted from the code or CLI | [docs-drift.line.toml](docs-drift.line.toml) | intermediate | weekly schedule + entry `inputs` | 0–1 PR | read-only check first, repo check command as truth, re-check before the PR |
| Triage a new production incident | [incident-triage.line.toml](incident-triage.line.toml) | advanced | webhook from incident.io | 1 incident update | Decision gate skips noise, Prompt Agent with read-only telemetry MCPs, evidence gate |
| Labeled issue to verified draft PR | [issue-to-pr.line.toml](issue-to-pr.line.toml) | advanced | GitHub `issues.labeled` + label filter | 1 draft PR | evaluator-optimizer loop with a bound and a human fallthrough |
| Triage a bug report with human approval | [bug-triage-approval.line.toml](bug-triage-approval.line.toml) | advanced | manual | 1 issue after approval | Decision Agent gate, approval at `wait` before a write |

Shared Agents:
- [worker.agent.toml](worker.agent.toml): Prompt Agent for most stages.
- [evidence-gate.agent.toml](evidence-gate.agent.toml): Decision Agent that answers "is the cause proven?" (bug and incident triage).
- [alert-gate.agent.toml](alert-gate.agent.toml): Decision Agent that answers "is this alert worth investigating?" (incident triage).
- [telemetry-investigator.agent.toml](telemetry-investigator.agent.toml): Prompt Agent with read-only incident.io, ClickHouse, and PostHog MCP servers for logs, traces, and analytics (incident triage).
- [incident-poster.agent.toml](incident-poster.agent.toml): Prompt Agent whose only permission is posting one incident.io update (incident triage). It runs on its own `example-writer-machine`, because permissions belong to a Machine's gateway profile: a separate Agent on the same Machine would share the write rule and the investigator would not stay read-only.

Each Line's `[line] description` is the one-sentence answer to "what does this Line do?"; it is what people see in the Lines list. The header comment adds level, deliverable, and what the file teaches.

Rules every row follows, so you can rely on them when adapting one:

- **Stop conditions are explicit.** `[limits]` sets `max_iterations` and `timeout`. Every back-edge has its own `max_iterations`, and the "loop exhausted" case routes to a human (`$.iterations.exhausted`) rather than falling through silently.
- **Failure is never routed to `done` by an `always` edge.** Stage-to-`done` edges match a success value. Everything else parks at `wait` with one agentic resume, or goes to Manager recovery.
- **External text is data.** Prompts that read PRs, issues, logs, or reports say so, and write stages deduplicate before they post.
- **Writes are the minimum the use case needs** and are named in the stage prompt. Automatic triggers start read-only (`dry_run = true`) until a reviewed run shows the expected writes.

### Adapting the new rows

| File | Change before deploying | Test safely | What usually lies |
|---|---|---|---|
| pr-review-on-label | `repositories`, label name, review focus in the prompt | Fixture payloads for the intended label and for another label (must not match); then one approved label on a test PR | A posted review that has no real `review_url`, or a review of a stale head SHA |
| nightly-ci-failures | cron, `timezone`, `inputs.repository`/`branch` | Manual run with `dry_run = true`; check `failure_groups` and the would-be issue text; flip to `false` only after approval | Grouping by job name instead of cause; duplicate issues for one cause |
| docs-drift | cron, `inputs.repository`, `check_command` (your repo's docs/example validator) | Manual run with `dry_run = true` against a branch where you broke one documented flag; the finding must cite the `--help` or schema evidence | A "fixed" PR whose check was never re-run; docs bent to match a product bug |
| incident-triage | webhook `path`, the incident.io webhook body (`incident_id`, `alert_text`), read-only MCP servers on the investigator, two Machines: a read-only gateway profile for the investigator and one incident-update write rule on the poster's Machine only, alert-gate criteria | Send a recorded incident payload to a test Line with `dry_run` left as a literal `true`; check the brief and that a test alert is skipped | A plausible cause with no query behind it; `evidence_refs` must let a human rerun every claim |
| issue-to-pr | `repositories`, label, branch naming, `budget_usd` from your own estimate | A labeled issue in a sandbox repo; confirm the verifier reruns the new test on base and head | An implementer summary claiming tests pass; verify re-runs them instead |
| bug-triage-approval | Decision criteria in [evidence-gate.agent.toml](evidence-gate.agent.toml), issue template | Manual run on a known, already-fixed bug; decline at approval to confirm no write | A confident hypothesis graded as proof; the gate exists for this |

Two contract details these files show, which schema validation also enforces:

- Schedule `inputs` must be entry params that the `start` transition binds. A value that only a later stage needs, such as `dry_run`, is still declared on the first stage and passed forward.
- A loop's first pass seeds the feedback param with `{ type = "literal", value = "" }`, so the stage contract stays required on every pass.

## Agent and Machine context

Every Prompt stage references `example-worker`, defined in [worker.agent.toml](worker.agent.toml); the triage Line's Decision stage references `example-evidence-gate`. The complete stage `prompt` overrides that Agent's fallback prompt; the Line declares the stage-specific params and outputs. Replace example names and Machine/model choices with approved resources from the user's Factory. The Machine must have the Islo CLI, the installed skills, and the repository/provider tools and access needed by the chosen example. For PR work it must contain the approved checkout and authenticated GitHub tooling; for Linear comments it needs the approved provider connection. Tokens never belong in these files.

Follow [the setup and approval workflow](../references/create-a-line.md). Inspect the installed schemas, validate/create the adapted Agent before the Line, and validate the **whole** Line with `islo factory line validate FILE`. Validation checks schema and references; it does not grant permission to deploy, start a run, post comments, or publish Knowledge. The validator accepts only the expected unknown-Agent error when the portable example Agent has not been installed; that proves schema shape only, without reaching complete input/output contract validation. Resolve the Agent before claiming complete validation, including every retry option's required target inputs.

The manual report Line takes string input `request`; the manual PR Line takes string input `task`. The integration Line binds `issue_id` from the provider payload. Every stage emits standard `summary`, including on a blocker. Array handoffs stay arrays through `type = "output"`; a consumer never extracts IDs from prose. Blocked outcomes park at `wait` with an explicit agentic resume transition so the Manager can resolve the blocker or end the run as failed, rather than claim success. Publication/comment references are optional only so a blocked outcome can omit them: Agent instructions require real references on success.

## Pick the final deliverable first

The `publish-draft` and `review-prs` handoffs require `$.status == "succeeded"` before consuming producer outputs; `review-prs` also requires a non-empty `pull_requests` list, so a "successful" stage that opened nothing cannot reach review. If `investigate` or `implement` fails, neither handoff matches: the engine invokes failed-stage Manager recovery without resolving the downstream params. Final stages that return an explicit `blocked` result instead take their existing `wait`/Manager path. Trigger entry transitions remain unconditional.

Each `wait` retry option explicitly supplies its target's required inputs: `retry-publication` binds the investigator's `draft` and `evidence_refs`, `retry-review` binds the implementer's `pull_requests`, and `retry-comment` binds the run input `issue_id`. These mappings preserve typed values and pass complete contract validation after Agent resolution; do not rely on a previous attempt's params to satisfy a declared transition contract.

| File | Final deliverable and publication | Stage outputs (types) |
|---|---|---|
| [final-report.line.toml](final-report.line.toml) | One report/text outcome, published as **one Knowledge item for the Line** by `publish`. The investigator does not publish. Retries update the same slug. A final artifact could serve the same purpose through the harness's supported artifact contract. | `investigate`: `summary:string`, `draft:string`, `evidence_refs:string[]`. `publish`: `summary:string`, `result:published\|blocked`, `report_slug:string?`. |
| [pr-comment.line.toml](pr-comment.line.toml) | PRs and their review comments are the outcome; **zero Knowledge items**. Existing PR/comment links are the deliverable references, without a duplicate report. | `implement`: `summary:string`, `pull_requests:string[]`. `review`: `summary:string`, `result:reviewed\|blocked`, `comment_urls:string[]`. |
| [labeled-comment.line.toml](labeled-comment.line.toml) | A Linear triage comment is the outcome; **zero Knowledge items**. Only issues created with or gaining the intended label enter the Line. | `comment`: `summary:string`, `result:commented\|blocked`, `comment_url:string?`. |

Example stage results (illustrative values, not already-published resources):

| Line / stage | Result |
|---|---|
| Final report / investigate | `{"summary":"Compared two designs using local evidence.","draft":"Design A meets the requested constraints...","evidence_refs":["https://example.test/evidence/1"]}` |
| Final report / publish | `{"summary":"Published the final comparison report.","result":"published","report_slug":"final-report-RUN_ID"}` |
| PR/comment / implement | `{"summary":"Implemented the requested change; focused checks passed.","pull_requests":["https://github.com/example/app/pull/42"]}` |
| PR/comment / review | `{"summary":"Reviewed the change and posted the findings.","result":"reviewed","comment_urls":["https://github.com/example/app/pull/42#issuecomment-1"]}` |
| Labeled comment / comment | `{"summary":"Posted the requested triage findings.","result":"commented","comment_url":"https://linear.app/example/issue/EX-1#comment-example"}` |

For report publication commands, see the [Knowledge surface example](../../surfaces/references/knowledge.md#publish-a-markdown-document). Only the owning stage opens the Surface. Intermediate summaries, evidence handoffs, PRs and comments do not each need their own Knowledge item. A comment that is itself the requested action stays a comment; a separate final report/text deliverable is the case that requires artifact/Knowledge publication.

## Label-only trigger checks

The bundled label-only example uses the catalog's `issue.labeled` event and `scope = "selected"`, `labels = ["islo"]`. Empty team/project/state lists would add no restriction. Under selected scope, populated dimensions combine with AND and alternatives within a dimension with OR; label IDs/names match case-insensitively. Under all scope, the Linear selector bypasses those criteria. See [trigger semantics and safe verification](../references/triggers.md#linear-label-only-selection) and the [bad counterpart](../lines-bad-examples/all-issues.line.toml).

| Synthetic provider case | Expected for `labeled-comment.line.toml` |
|---|---|
| Create with intended label (including a case variant) | Match |
| Create unlabeled or with only another label | No match |
| Add intended label to an existing issue | Match |
| Title update retaining intended label, unrelated label addition, or removal | No match |

Use the current catalog payload shape and actual matcher in local fixtures first. Schema validity alone does not establish correct filtering. Real provider events, including negative tests that could accidentally start a run, require approved effects. Reading or validating these examples authorizes none of those writes. The [bad example explanations](../lines-bad-examples/README.md) pair defects with these corrected files.
