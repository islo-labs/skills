# Authoring and publishing a View

A View is built on the Machine as static files, packaged into one JSON bundle by `islo view build`, and published to the same View with `islo view publish`. Check `islo view build --help` and `islo view publish --help` for current flags.

## Build output

Create a `dist/` directory with:

| File | Purpose |
|---|---|
| `dist/index.html` | Initial markup. It is sanitized when rendered. |
| `dist/app.js` | Application code as one bundled IIFE. Compile React and every dependency into it. |
| `dist/style.css` | Styles. |
| `dist/assets.json` | Optional. Maps asset names to `{media_type, data}` with base64 `data`. |

Reference a local asset as `islo-asset:NAME` in markup and CSS. Do not use external URLs or a CDN. Make the application accessible and self-contained: it runs in a sandboxed frame with no network and no access to the Islo app session.

Application code and styles are separate bundle fields from the markup. The markup alone is sanitized, so scripts and styles must come from `app.js` and `style.css`.

## Package and publish

```bash
islo view build --directory dist --bundle-output /tmp/view-bundle.json
islo view publish VIEW_UUID --input /tmp/view-bundle.json --revision N --request-id REQUEST_UUID
```

- `build` validates and packages the output. Fix its errors before publishing.
- `publish` sends the bundle to the same View atomically. No pre-existing publisher and no permanent producer compute is required.
- `--revision` is the current revision you observed. Use the revision returned by the last publication, or the one from the View's `get` for a first edit.
- `--request-id` is a stable UUID. Reuse the same UUID when you retry the same publication.

## Revisions, retries and conflicts

- A successful publication advances the View revision. Use the returned revision for the next edit or publication.
- An identical retry keeps its original revision, request ID and content. It does not publish twice.
- A failed upload or validation leaves the last good publication intact.
- If another publisher used the same observed revision first, you get a conflict. Re-read the View (`get`) and its current publication, then decide how to merge your change. Never silently overwrite another edit, and re-read before proposing changes.

## Configure

Use the configure operation from `islo schema view` to set the View's profile and API capabilities. An agent or application can propose `profile_id` and `api_capabilities`, but only the authorized owner outside a sandbox can approve a scope expansion. Use the current revision and a stable request UUID for configure as well.

A static View, or one that only reads connected providers, needs no API capabilities.
