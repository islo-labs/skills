# From inspected behavior to an Islo Line

Read [create Lines](../../islo-create-lines/SKILL.md), its design, checklist, good/bad Agent examples and trigger references, plus [chat cards](../../islo-chat-cards/SKILL.md) and [Line runs](../../islo-line-runs/SKILL.md) before designing. This reference adds migration-specific decisions; installed schemas and live inventory remain authoritative.

## Inventory first; reuse deliberately

Run `islo factory list --output json` for the normal authentication check; missing/invalid authentication follows islo-create-lines, other failures need diagnosis. List Factories, confirm the user's selected Factory (an inherited current Factory is not selection), and use that explicit `--factory` for scoped reads:

```bash
islo factory current --factory FACTORY_KEY -o json
islo factory machine list --factory FACTORY_KEY -o json
islo agent list --factory FACTORY_KEY -o json
islo factory line list --factory FACTORY_KEY -o json
islo factory triggers list -o json
islo schema factory --short
islo schema agent
islo status -o json
```

Inspect plausible reusable resources with their `get` commands, including each candidate Machine's published build, repos/refs, tooling, environment and gateway names; each candidate Agent's type, contract, instructions and privileges; and matching Lines' full definitions and triggers. Check command help first. Compare by source automation ID, repository, trigger scope, semantic purpose and done condition, not name alone. For `--all`, deduplicate proposals across the whole batch. Reuse an existing match or propose an explicitly approved update; do not silently make a second Line/Agent. Classify evidence as observed, inferred default or unresolved. If discovery is denied/unavailable, say so and block decisions that depend on absence.

Inventory tenant environments/gateway profiles according to [runtime context](../../islo-chat-cards/SKILL.md#where-you-are-running). Inside (`ISLO_LINE_RUN_ID` set or sandbox access denial), inspect Machine attachments; never call denied tenant-list surfaces or read secret values. Environment/profile/connection lifecycle is tenant-wide and retained when a Factory is removed.

Load [bounded run discovery](../../islo-line-runs/references/line-run-discovery.md). Known exact run IDs/links come first; otherwise at most three targeted page requests total, including continuation, then at most one recent fallback page. Reuse results, retain Factory and known Line scope, include failed/stopped runs, verify exact artifact identity, and do not fan out across Factories. Example (substitute the actual source identity):

```bash
islo factory line-run list --factory FACTORY_KEY --line ricco-vector-health --q auto-ricco-fixture --paged --limit 20 --sort -created_at -o json
```

A bounded miss does not prove no prior run. If a previous start may have succeeded, report lookup incomplete and request an exact run identifier; never restart. Duplicate-PR discovery is a separate read against the scoped repo with exact issue/cause/branch identity, including already open relevant PRs. Recheck immediately before a push/PR; ambiguous prior write outcome blocks a retry.

## Capability-fit table

Before a card, record `requirement → observed resource/build/schema evidence → fit or blocker` for each requirement:

- Clone/read every approved repo/ref, permitted actor identity, build toolchains and test fixtures.
- Docker daemon/container permissions, browser/display needs, command runtimes and filesystem access.
- Every required host, port and protocol, including clone hosts, registries, package mirrors and HTTP/PHP health-check targets; explicit security/network allow rules and read/write scope.
- Each provider write and its approved destination, integration scope, actual Machine/gateway permission boundary, and safe dry-run behavior.
- Agent types, semantic contracts, typed transitions, time/cost/iteration/attempt limits, any concurrency requirement and human approval boundary supported by the installed schema.

An installed binary is not proof Docker can start containers, a host is reachable or a provider write is permitted. Use observed readiness/approved checks; do not test writes during discovery. Missing evidence is unresolved, missing capability is a blocker. Never invent fields or a Job fallback. Separate Machines/gateway scopes when the source needs read/write isolation; output text saying “read-only” is not a permission boundary. Shared workspace is allowed only on the same Machine; separate Machines hand off typed values or approved artifacts.

## Trigger semantics

Use `islo factory triggers list`, the relevant `triggers get PROVIDER EVENT`, and `islo schema factory --short` on **each migration**. Record CLI version, timestamp and the relevant nonsecret schema/catalog excerpt in the local mapping evidence. Do not claim a cached example is live evidence. Confirm event payload, selectors, filters, outputs, run identity and concurrency semantics. Test inclusion and exclusion cases locally first; live provider test events and their possible effects need approval.

For schedules, compare RRULE + DTSTART + timezone + exclusions, not just a human label. Standard cron DOM/DOW semantics can be OR; `23 9 1-7 * 1` is not a safe first-Monday translation. Only use an exact native representation when the installed scheduler proves its semantics. Otherwise propose a broader supported schedule plus an explicit deterministic Script Agent gate, disclose extra no-op invocations and their cost, and get agreement. If the required gate/schedule cannot be expressed, stop.

For the Ricco fixture: propose `23 9 * * 1`, timezone `Asia/Jerusalem` **only after confirming live support**. A Script Agent evaluates the trigger's intended instant in that IANA timezone and continues only for `weekday == Monday` and `1 <= day <= 7`. Other Mondays finish skipped without tests or writes (normally 3–4 extra no-op runs/month). Use the trigger's scheduled instant, not delayed worker wall time. If the runtime cannot supply it, record a blocker; do not guess across a month boundary. Test local DST, a first Monday on the 1st/7th, later Mondays, and delayed execution. Preserve any DTSTART/count/until/exclusions separately; the simple date predicate does not implement every RRULE.

## Agent and output mapping

Derive stages from behavior; do not make one Islo stage for every Devin field.

| Work | Agent | Contract example |
|---|---|---|
| Parsing, exact date gate, safe commands | Script | `summary:string`, `should_run:boolean`, `skip_reason:string`, `scheduled_at:string` |
| Evidence/readiness classification | Decision | `summary:string`, semantic enum such as `ready|blocked|skip`; evidence references |
| Diagnosis, repo inspection, minimal fix | Prompt | `summary:string`, `verdict` enum, typed per-vector causes, verified patch/artifact or PR reference |

Every stage declares required concise `summary` and semantic typed outputs in the installed Agent-stage schema. Confirm how Script/Decision native results map into those outputs; do not assume Prompt-only features work on other types. Bind typed outputs into the next stage; no prose scraping. Validate the whole Line, including Agent references, params, outputs and transitions. Use the built-in Manager unless observed requirements justify another. All routes, including skip, blocked, infrastructure/provider failure, exhausted retry and success, must terminate or park explicitly for a bounded approved decision.

Agree a real USD per-run cap, time cap, per-stage attempts and maximum iterations; no unbounded repair loops. Keep them within installed schema fields and explain any cap that needs an external enforcement mechanism as a blocker. Do not copy `max_acu_limit=10` into `budget_usd=10`: units differ. Use workload/model evidence to estimate Islo cost and seek agreement; a sample cap is only a proposal.

## Permissions, card and verification

List each local-only effect separately from external writes. `dry_run` is a declared **Line/Agent input**, not an invented platform switch. Initial scheduled/event runs require `dry_run=true`, with an enforced check immediately before every push, PR/comment/notification or other external write. Skip/dry-run/healthy paths emit final typed results without provider writes. Unapproved risky writes park for a human gate supported by the installed Line schema, or stop before the write and request approval; never treat an Agent's readiness verdict as human consent.

Use the exact [card contract](../../islo-chat-cards/references/drafts.md#line-draft-cards). Put typed contracts in step purposes, bounds/verification/failure route in description/flow, assumptions in `assumed`, and all writes (including test events) in `you_get.writes`. Multiple Machines/resources must all be named in `creates`/`reuses` and explained in Details even though `runs_on.machine` shows the primary Machine. No unlisted JSON fields, URLs or connection-status claims. `needs` contains provider IDs only. Unresolved budgets, destination scopes or capability blockers must be resolved before approval/creation, not hidden by `assumed`.

After explicit `approve`, follow islo-create-lines in dependency order: integration gate → approved Factory and tenant attachments → published usable Machines → validated reusable Agents → validated Line last. Check installed help for concrete commands; validation may require saved Agent references. Inspect saved definitions and versions after saving. Approval must include a uniquely named temporary manual Line's deploy/run/removal for the isolated Agent check; track ownership, do not remove it while a run is active/unknown. Run an approved isolated stage and then an approved end-to-end `dry_run=true` scenario; inspect summaries, handoffs, branches, trigger matches/exclusions, artifacts and zero external effects. Unexpected provider/model failures must be reported at the actual boundary, never called a successful model check. Only then seek separate approval to enable scheduled writes. Never disable the original Devin automation automatically; disclose simultaneous schedules and agree ownership before enabling the replacement.
