# Ricco: sanitized worked migration

## Contents

- [Export and inspect](#export-and-inspect)
- [Schedule and behavior checks](#schedule-and-behavior-checks)
- [Complete example card](#complete-example-card)
- [From reviewed draft through approved deployment](#from-reviewed-draft-through-approved-deployment)

This is an offline, ticket-derived reconstruction of “Ricco monthly vector health check,” **not a captured live Devin export**. No original export was attached to ISL-3447. The implementation sandbox reports a Devin connection but has neither `DEVIN_ORG_ID` nor `DEVIN_API_KEY`; that is insufficient to fetch the source. Never discover credentials on disk to fill this gap. On a real migration, replace the fixture with the authorized export and re-inspect every field. IDs, people, history, tools and network names here are sanitized examples, not claims about the user's tenant; `vectors.example.test` requires actual endpoint discovery.

## Export and inspect

Read SKILL.md and its references, check Devin with `islo status -o json`, then export the selected source using the helper. For an offline rehearsal, read [ricco.json](../tests/fixtures/ricco.json); [page-1.json](../tests/fixtures/page-1.json) and [page-2.json](../tests/fixtures/page-2.json) demonstrate all-automation pagination and stable ID ordering.

[ricco-field-ledger.json](../tests/fixtures/ricco-field-ledger.json) accounts for every JSON pointer, including containers and empty values. It maps the full action to check/diagnose/evidence/publish behavior, preserves the repo and final contract, records provenance-only history as ignored with reasons, and marks the placeholder host and concurrency enforcement unresolved. In a real ledger, inspect each row's actual behavior rather than copying the example's rationale. Source `max_acu_limit=10` stays ACU provenance. The example's USD 5 is an independently proposed cap requiring workload estimation and agreement, not a conversion.

## Schedule and behavior checks

The fixture's RRULE is first Monday monthly at 09:23 `Asia/Jerusalem`. Read the **live** trigger catalog and Factory/Agent schemas. If weekly cron and IANA timezone support are confirmed, propose `23 9 * * 1` plus a Script Agent gate on the intended scheduled instant. Do not use `23 9 1-7 * 1`: DOM/DOW may combine with OR. The weekly proposal adds 3–4 no-op invocations in other weeks; disclose both their execution and cost. It does not provide missing historical catch-up, DTSTART or exclusion semantics.

A deterministic predicate for this specific fixture (not a general RRULE engine):

```python
def first_monday(scheduled_at):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    instant = datetime.fromisoformat(scheduled_at.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError("An offset-aware intended scheduled instant is required")
    local = instant.astimezone(ZoneInfo("Asia/Jerusalem"))
    return local.weekday() == 0 and 1 <= local.day <= 7
```

Call only on invocations from the approved Monday 09:23 scheduler; local manual tests provide an explicit simulated instant. Do not substitute worker start time for missing trigger metadata. If the installed runtime cannot bind the intended instant or enforce source single-flight concurrency, stop dependent activation. Do not invent a trigger output path or lock service. Test the first Monday on days 1 and 7, later Mondays, local month boundaries, Jerusalem DST offsets, and delayed execution with the same original instant.

The Machine must clone `shrkwv/ricco`, start Docker containers and run the actual repository's credential-free vector and HTTP/PHP tests. Discover exact commands, images, endpoints and expected responses in that repo during migration; this package does not invent them. Explicitly inspect GitHub, image-registry and actual vector/HTTP dependencies against gateway/security policy. Missing credentials for a credentialed vector mean excluded-with-reason or blocked as the source requires, never “passed.” Separate reproducible code defects from DNS/allowlist/network failures.

Behavior branches to verify:

| Evidence | Required outcome |
|---|---|
| First Monday, all credential-free vectors and HTTP/PHP checks healthy | Healthy verdict and per-vector causes/evidence; no PR |
| Proven code defect, local minimal patch retests successfully, no matching PR | Dry-run shows proposed patch only; separately approved write run may open at most one minimal verified PR |
| DNS/allowlist/external outage only | Blocked verdict with network cause; no speculative code PR |
| Exact relevant open PR already exists | Report/reuse its reference; no duplicate push/PR |
| Later Monday | Final skipped result; no test/diagnosis/writes |
| Failed test execution, provider/inference failure or uncertain prior push | Explicit blocked/failed path with evidence; no blind retry or success claim |

## Complete example card

This is a **shape-valid illustrative card**, not evidence of live validation or an approval-ready tenant proposal. The sample existing resources, models/provider IDs, exact hosts, scheduled-instant support, concurrency fit and USD/time caps must be resolved from live inventory and user choices first. Do not ask for approval or deploy it with those choices unresolved. On a real request emit the complete revised card with only supported fields and every guessed field path in `assumed`; no status claims or URLs inside it.

```islo-line-draft
{
  "assumed": [
    "runs_on.factory",
    "runs_on.machine",
    "reuses",
    "needs",
    "starts_when",
    "steps.2.model",
    "steps.4.model",
    "details.environment",
    "details.gateway",
    "details.size",
    "you_get.max_cost_usd",
    "you_get.max_minutes"
  ],
  "creates": [
    "6 reusable Agents (month-gate, vector-check, diagnose, evidence-gate, pr-publisher, final-verdict)",
    "1 Line ricco-vector-health",
    "1 uniquely named temporary manual Line for isolated Agent check, then remove after terminal result"
  ],
  "description": "Sanitized proposed blueprint: credential-free vector and HTTP/PHP checks on shrkwv/ricco; classify code defects versus sandbox-network failures; at most one verified minimal PR only for a proven defect. Proposed caps need agreement and live capability validation. Initial scheduled validation uses dry_run=true.",
  "details": {
    "environment": {
      "name": "example-ricco-env",
      "origin": "existing"
    },
    "flow": "month-gate -> vector-check -> diagnose -> evidence-gate -> publisher only for verified broken -> final-verdict. Date skip/healthy -> final directly; blocked -> final blocked then human review; failures -> failed. Same-Machine check+diagnose share workspace; typed verified patch handoff to separate write Machine, reapply and retest before publication. No loops; one attempt/stage, max_iterations 6; 15m check cap within proposed 60m/$5 run cap. Verify schema/catalog + resource reuse, validate manifests, inspect saved definitions, unique isolated Agent check, then manual dry-run of healthy/broken/network/duplicate and schedule inclusion/exclusion fixtures; inspect summaries/handoffs/artifact and zero writes. Separate approval after successful dry-run before scheduled writes.",
    "gateway": {
      "auth": "Gateway-managed GitHub/model credentials; read scope for diagnosis, distinct write profile only for publisher; vectors.example.test is a sanitized placeholder requiring actual host discovery.",
      "host": "github.com, ghcr.io, registry-1.docker.io, vectors.example.test",
      "name": "example-ricco-read-gateway",
      "origin": "existing"
    },
    "repos": [
      "shrkwv/ricco"
    ],
    "retained_resources": [
      "example-ricco-env environment",
      "example-ricco-read-gateway profile",
      "example-ricco-write-gateway profile",
      "provider connections"
    ],
    "size": "Proposed Docker-capable Linux Machine; confirm repo clone, Docker daemon, Python/PHP, exact vector targets, registries and network/security rules before approval."
  },
  "draft": 1,
  "line": "ricco-vector-health",
  "manager": "built-in",
  "needs": [
    "github",
    "openai"
  ],
  "on_failure": "Date skip -> final skipped. Healthy -> final healthy. Network, permissions, unknown duplicate or unproven cause -> blocked report and human review before writes. Failed stages/exhausted attempts stop failed, never success. One attempt per stage, no repair back-edge; max 6 stage visits, 60m and proposed $5 cap. Human consent is separate from Decision readiness.",
  "reuses": [
    "example-ricco-factory (sample inventory assumption)",
    "example-ricco-read Machine: read-only provider scope for gate/check/diagnose/evidence/final",
    "example-ricco-write Machine: approved GitHub branch/PR rules for publisher only",
    "example-ricco-env environment",
    "example-ricco-read-gateway and example-ricco-write-gateway profiles",
    "GitHub and model-provider connections (identities to confirm)"
  ],
  "runs_on": {
    "factory": {
      "name": "example-ricco-factory",
      "origin": "existing"
    },
    "machine": {
      "name": "example-ricco-read",
      "origin": "existing"
    }
  },
  "shared_workspace": [
    [
      2,
      3
    ]
  ],
  "starts_when": {
    "scope": "shrkwv/ricco only; Asia/Jerusalem; cron 23 9 * * 1 plus deterministic scheduled-instant local date gate (Monday, day 1–7); 3–4 extra no-op invocations per month. Confirm installed timezone/instant support.",
    "text": "Proposed weekly Monday 09:23 invocation, gated to the first Monday monthly; initial manual validation before schedule enablement."
  },
  "steps": [
    {
      "agent": "ricco-month-gate",
      "kind": "script",
      "origin": "new",
      "purpose": "Intended scheduled instant + dry_run:boolean in; required summary:string, should_run:boolean, skip_reason:string out. Later Mondays end skipped; only first Mondays reach checks."
    },
    {
      "agent": "ricco-vector-check",
      "kind": "script",
      "origin": "new",
      "purpose": "Approved repo + dry_run in; discover and run credential-free vector and HTTP/PHP tests in Docker; summary:string, evidence:object with per-vector results and exact commands out; timeout 15m."
    },
    {
      "agent": "ricco-diagnose",
      "kind": "prompt",
      "model": "codex",
      "origin": "new",
      "purpose": "Typed evidence in; diagnose code versus DNS/allowlist/network failures without writes. summary:string, verdict:healthy|broken|blocked, causes:object[], patch:string, verified:boolean out; local fix/retest only on proven breakage."
    },
    {
      "agent": "ricco-evidence-gate",
      "kind": "decision",
      "origin": "new",
      "purpose": "Typed diagnosis in; summary:string, readiness:ready|blocked|skip and reasons:string[] out. Healthy skips repair publication; network-only failures block, never masquerade as code defects."
    },
    {
      "agent": "ricco-pr-publisher",
      "kind": "prompt",
      "model": "codex",
      "origin": "new",
      "purpose": "Verified patch + dry_run + explicit write approval in; recheck duplicate PR by exact cause/repo immediately before push. summary:string, result:dry_run|created|duplicate|blocked, pull_requests:string[] out (max 1). No writes without approved effects or with dry_run=true."
    },
    {
      "agent": "ricco-final-verdict",
      "kind": "script",
      "origin": "new",
      "purpose": "All paths pass typed diagnosis/skip data; required summary:string, verdict:healthy|broken|blocked|skipped, per_vector_causes:object[], checks:string[], pull_requests:string[] (max 1) and one final report artifact out. No PR when healthy."
    }
  ],
  "title": "Ricco monthly vector health check",
  "updated": [],
  "you_get": {
    "max_cost_usd": 5,
    "max_minutes": 60,
    "result": "One final report artifact: verdict and per-vector causes/evidence, commands/tests, skipped or blocked reasons, and optional existing/new PR reference. Healthy => no PR; real verified breakage => at most one minimal PR; sandbox-network issues => blocked.",
    "writes": "Initial dry-run: no external writes. Separately approved write mode may create one branch, minimal commit(s), push and at most one PR in shrkwv/ricco, after duplicate check and successful verification. No comments, notifications, merges, original Devin edits, or live provider test events. Local Docker/test effects and one Islo report artifact only during dry-run. Temporary isolated-check Line deploy/run/removal included; no external effects allowed."
  }
}
```

## From reviewed draft through approved deployment

This procedure is a worked **approval boundary**, not authorization to run the mutations below. Keep all resources unchanged while exporting, inspecting, inventorying and preparing local draft files. Resolve the example's blockers using live evidence; agree limits and effects; emit one complete revised card, then wait for the user to write `approve`.

After that approval, read the current islo-create-lines creation and integrations guidance. Check required providers and wait for any missing connection using its normal connection gate. Inspect installed schemas/help again; author Machine/Agent/Line manifests from those schemas and the approved contracts. Save the Factory/tenant attachments first if approved, build/publish Machines, then validate/create each reusable Agent. Deploy the Line last, initially manual for isolation or with enforced scheduled `dry_run=true` as approved. Do not copy this example into schema fields.

Concrete validation and inspection commands (paths/names refer to the manifests/resources produced from the approved, resolved draft; run from the migration work directory):

```bash
islo schema factory --short
islo schema agent
islo agent validate ricco-check.agent.toml --factory FACTORY_KEY
islo agent create ricco-check.agent.toml --factory FACTORY_KEY
islo agent get ricco-vector-check --factory FACTORY_KEY -o json
islo factory line validate ricco.line.toml --factory FACTORY_KEY
islo factory line deploy ricco.line.toml --factory FACTORY_KEY --dry-run
islo factory line deploy ricco.line.toml --factory FACTORY_KEY
islo factory line get ricco-vector-health --factory FACTORY_KEY -o json
```

Use the selected Factory explicitly for **all** scoped operations, including create/validate/deploy (either `--factory FACTORY_KEY` on each command or the installed CLI's explicit Factory selection). Repeat Agent validation/creation/get for every approved Agent and inspect saved Machine versions/readiness; an unknown-Agent validation error is incomplete validation. The CLI's `deploy --dry-run` previews deployment: it does **not** substitute for running the Line with the workload input `dry_run=true`.

Follow islo-create-lines' unique temporary manual Line procedure for an isolated Agent check with the approved deploy/run/removal effects. After terminal results and ownership confirmation, remove only that temporary Line. Run the approved full Line with representative test inputs:

```bash
islo factory line run ricco-vector-health --factory FACTORY_KEY --params-file ricco-approved-dry-run-input.json
islo factory line-run status RUN_ID --factory FACTORY_KEY -o json
```

The input file must match installed declared params and include `dry_run: true` and an explicit fixture instant for a manual date-gate check. Do not pass an invented platform `--dry-run` run flag. Wait for the run, inspect stage summaries, typed handoffs, Machine/workspace boundaries, local verification evidence, final verdict/per-vector causes and the one report artifact. Check each branch in the table with approved fixtures, not uncontrolled real events. Verify no external provider write occurred. A provider `402` after reaching inference is evidence only of reaching that boundary; record the remaining model-dependent verification limitation, never call diagnosis complete.

Only after successful dry-run verification seek **separate explicit approval** for enabling scheduled writes, including the precise branch/commit/push/PR scope, agreed caps and schedule ownership. Recheck duplicate PRs and resource/run state before enabling. Inspect saved schedule, timezone, gate and `dry_run` binding after the approved deployment. Keep the source Devin automation unchanged; if it is still enabled, disclose overlapping schedules and resolve ownership with the user before enabling replacement writes. Source disable/delete is outside this workflow.
