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

The frame can be as narrow as 360px: on a phone, or beside the chat. Size the layout to the frame, not the screen. Use fluid widths (`minmax(0, 1fr)`, `%`, `flex-wrap`) instead of fixed-width columns, stack columns into one below about 640px with a media query, and let wide tables scroll inside their own container. Check the View at 360px before publishing.

## Package source

Include the editable source, dependency manifest and lockfile, toolchain version, build configuration/instructions and required local assets. Use an explicit allowlist of reviewed files from the project root. For a React project, adapt this example to the files the build actually needs:

```bash
tar --format=ustar -czf /tmp/source.tar.gz package.json package-lock.json .node-version build.mjs BUILD.md src public
```

`BUILD.md` should record the toolchain, frozen dependency install, build and preview commands, the required output contract, and any nonsecret prerequisites. Include other required config such as `tsconfig.json` or `vite.config.ts` when used. Check that the selected files contain no credentials. Exclude every environment file (`.env`, `.env.*`), credential file (including authenticated `.npmrc`), tokens, keys, `.git`, dependency caches, `node_modules`, generated output (`dist`, `build`, `target`) and the archive itself. Do not copy the whole workspace or embed Machine credentials.

Use a gzip-compressed plain tar with relative regular files/directories only: no links, special files, traversal, drive paths or duplicate paths. Limits are 25,000,000 compressed bytes, 64,000,000 expanded tar bytes, 32,000,000 total file bytes and 2,000 entries. Keep the exact archive for publication retries; repacking can change gzip/tar bytes.

## Package and publish

```bash
islo view build --directory dist --bundle-output /tmp/view-bundle.json
islo view publish VIEW_UUID --input /tmp/view-bundle.json --source-archive /tmp/source.tar.gz --revision N --request-id REQUEST_UUID
```

- `build` validates and packages the output. Fix its errors before publishing.
- `--source-archive` attaches the reviewed archive to this immutable publication. Omit it for an intentional runtime-only publication; source is optional and is never sent to the viewer runtime. Each new publication must attach its own source; it is not inherited.
- `publish` sends the bundle to the same View atomically. No pre-existing publisher and no permanent producer compute is required.
- `--revision` is the current revision you observed. Use the revision returned by the last publication, or the one from the View's `get` for a first edit.
- `--request-id` is a stable UUID. Reuse the same UUID when you retry the same publication.

## Revisions, retries and conflicts

- A successful publication advances the View revision. Use the returned revision for the next edit or publication.
- An identical retry keeps its original revision, request ID, runtime and exact source bytes. Never regenerate the archive or change its content under the same request ID. It does not publish twice.
- A failed upload or validation leaves the last good publication intact.
- If another publisher used the same observed revision first, you get a conflict. Re-read the View (`get`) and its current publication, then decide how to merge your change. Never silently overwrite another edit, and re-read before proposing changes.

## Configure

Use the configure operation from `islo schema view` to set the View's profile and API capabilities. An agent or application can propose `profile_id` and `api_capabilities`, but only the authorized owner outside a sandbox can approve a scope expansion. Use the current revision for configure. Export and recovery never approve capabilities, restore grants or change viewer permissions.

A static View, or one that only reads connected providers, needs no API capabilities.
