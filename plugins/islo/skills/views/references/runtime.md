# Runtime SDK and capabilities

Generated View code runs in a sandboxed frame with no network and no credentials. It reaches data only through the trusted host, using the SDK that the host injects as `window.Islo`. Every call returns a structured result `{status, data, error}`. Handle `error` and non-2xx `status` in the UI, including a "connect provider" or retry state.

## Provider reads

```js
const result = await window.Islo.provider(provider, path, { method, query, body });
```

- Use it for approved GitHub and Linear reads. The viewer's own connection is used, and the connection policy is viewer-only.
- `query` and `body` for provider requests are strings.
- Provider connection failures return a typed state. Render the Connect or Retry controls instead of an empty screen.
- Render results as application components. Never insert provider text as trusted host markup.

## Islo API requests

```js
const result = await window.Islo.request(method, canonicalRelativeApiPath, { query, body, idempotencyKey });
```

- `query` is a string map and `body` is JSON. `idempotencyKey` is optional and survives retries.
- Only explicitly opted-in public operations are available, within owner-approved method, route template, resource and schema bounds. Examples: `GET /factories/KEY/lines` and `POST /factories/KEY/lines/NAME/runs`.
- Unknown, internal, admin and credential routes are denied. Adding a new operation needs route metadata and an approved scope, not a View change.
- An executed operation keeps the viewer's actual Factory permissions.

## Writes need confirmation

Writes show a host-owned confirmation before they run. The confirmation is bound to the effective parameters, the viewer and the actual execution identity, expires after two minutes, and requires the current publication. If the request or authority changes, the host asks again. Cancelling the dialog executes nothing. Do not build your own confirmation as a substitute, and tell the person that a write needs their confirmation.

## Limits

- Eight-second execution bound per request.
- Descriptors up to 64 KB and responses up to 1 MB.
- At most eight requests in flight per frame.
- Stop, Reload, failure and unmount abort reads and previews. Do not rely on a late reply arriving.
- Browser frames give no hard CPU or memory quota. Do not claim hard per-frame resource isolation.

## Capabilities and approval

Declare what the View needs through the configure operation (see [Authoring and publishing](../SKILL.md#authoring)). Capabilities use bounded JSON-schema scopes: structural, type, enum, const and range constraints. Remote references, regex and combinators are not supported. Only the authorized owner outside a sandbox approves scope expansion.
