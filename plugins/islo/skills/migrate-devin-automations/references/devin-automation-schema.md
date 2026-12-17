# Devin export inspection and field accounting

The maintained helper uses these Devin v3 organization API endpoints:

- `GET https://api.devin.ai/v3/organizations/{org_id}/automations/{automation_id}` → one automation object.
- `GET https://api.devin.ai/v3/organizations/{org_id}/automations?first=200&after={end_cursor}` → `{items: [...], has_next_page: boolean, end_cursor: string|null}`. Omit `after` on the first request. Continue until `has_next_page` is false. A missing/repeated continuation cursor is an error, never a successful partial export.

Path and query components are URL-encoded separately. IDs with or without `auto-` and app URLs ending in `/automations/ID` are accepted; URL query/fragment metadata is ignored. The app URL's origin never determines the API origin. The actual API object is authoritative: do not infer that this checklist is a complete or fixed Devin schema.

## Exhaustive ledger

For each automation, recursively enumerate **every JSON path**, including container nodes, array indexes, empty arrays/objects, nulls and unknown fields. Use JSON pointers (escape `~` as `~0` and `/` as `~1`). Keep source values locally, with secrets masked. For every path record exactly one disposition:

| Disposition | Required evidence |
|---|---|
| mapped | Destination resource/stage/trigger/semantic contract, and why behavior is preserved |
| ignored | Concrete reason it cannot change execution; for example historical invocation timestamp retained as provenance rather than a trigger |
| unresolved | Missing interpretation, capability, identity, host, budget or permission; affected design/deployment blocked until resolved |

A container row groups child rows, it does not account for unread children. Never use a wildcard “everything else ignored.” Unknown fields are unresolved until inspected. Redacted credential values are not migrated; record the needed integration/environment **name**, never the value. Preserve intentional omissions and disabled source state; an export is not a request to enable it.

## Inspection checklist and semantic notes

| Source area (field names may vary) | Inspect and map |
|---|---|
| Identity | `automation_id`, name, description, kind, enabled state, creator/owner and run identity. Keep source ID as local migration provenance; map actor privileges deliberately using the installed run identity schema. A creator's name does not authorize impersonation. |
| History | created/updated times, last invocation/result, next run, links. Historical metadata is normally ignored for execution with a reason; inspect failures for environment assumptions and done behavior. Next-run metadata is evidence to compare the proposed schedule against, never a replacement schedule. |
| Actions | Every action type, order, target and full prompt, including nested branches/templates. Extract task, done condition, skip/no-op, repo/path scope, evidence, output, tool commands and all effects. Session creation in Devin may map to an Agent sandbox/session; do not reproduce the Devin API write. |
| Session settings | Repositories/refs, snapshot, working directory, tools/MCP, environment **names**, security profile, network allowlist, Docker/browser/toolchain, secrets dependencies. Map to observed Machine/Agent capabilities; block unknown refs/hosts or unavailable tooling. Never copy source credentials. |
| Triggers | Every schedule/webhook/event/manual trigger, RRULE, timezone, DTSTART, interval/count/until, inclusions/exclusions, conditions, payload selectors/bindings and multiple-trigger relationships. Compare actual match sets against live Islo semantics. |
| Run policy | ACU limits, timeout, concurrency, retries, notifications and result destinations. ACUs are not dollars. Propose a separate Islo estimate and obtain agreement. If concurrency/deduplication cannot be expressed by installed capabilities, block instead of inventing locking fields. |
| External writes | Sessions, commits/branches, pushes, PRs/MRs, comments/reviews, issue updates, notifications, callbacks, uploads and provider events in tests. List what translates, what disappears with Devin implementation, and what needs explicit approval. Read-looking commands can execute repository scripts with network effects; inspect them. |
| Results | Final verdict, per-item causes/evidence, links/artifacts, healthy versus failing output, failure classification and notification rules. Keep typed semantics; do not promise a successful inference response where credentials are absent. |
| All other fields | Inspect recursively. Record mapping/reason/unresolved, including opaque plugin config or unsupported action kinds. Never silently discard data just because it is not in this checklist. |

Only GET is permitted during export. No automatic disable/delete/edit of Devin automations and no undocumented endpoints for filling gaps. If a necessary detail is absent, mark it unresolved. The sanitized [Ricco example](../SKILL.md#ricco-example) illustrates the accounting method; real exports require their own complete ledger.
