# Export and recover an existing View

## Check the installed operations

Start with `islo schema view`, `islo view --help`, `islo view export --help`, `islo view publish --help` and `islo view schema`. Require export, `--include-source`, `--publication-id`, and publish `--source-archive`; the API schema must describe `/views/{view}/export` and `source_tar_gz`. If missing, report that the installed CLI needs upgrading (use the normal `islo update` path), keep the UUID and draft, and retry discovery after upgrading. A compatible CLI still needs a source/export-capable API, enabled tenant feature and owner access. Ask the operator to check those when the API rejects the operation. Never use old Factory View endpoints or raw API workarounds.

## Recover from a fresh chat or Machine

1. Resolve the existing UUID from trusted `explicit_view_target`, the person's View link, or authorized `islo view list`/`get` results. Do not create a replacement View or rely on the original chat/sandbox being available.
2. Export into a new or empty directory:

   ```bash
   islo view get VIEW_UUID
   islo view export VIEW_UUID --directory recovered-view --include-source
   ```

   Export reports `view_id`, `observed_revision`, the selected `publication` (including its UUID, revision and provenance), `source.state` and `source_restored`. `observed_revision` is the current View revision at export time. The publication's revision is its historical pre-publish revision, so do not use it as the next publish revision.
3. Inspect `recovered-view/export.json` and the restored `source/` before running anything. Source is publisher-authored code: review build scripts, dependencies and asset contents before executing them. `source.tar.gz` and `bundle.json` retain downloaded bytes; `runtime/` contains the selected runtime's `index.html`, `app.js`, `style.css` and `assets.json`. The runtime envelope is not a publish request; rebuild with `islo view build`.
4. Follow the restored project's toolchain/build instructions. Install from its lockfile with the frozen install command (for example `npm ci`), edit the source, then rebuild React and dependencies into the IIFE output described in the Authoring and publishing reference linked from the skill. Preview using the project's documented preview command and inspect the changed interface before publishing. Use local fixture data for host SDK calls in a standalone preview; preserve host credential isolation and confirm connected behavior in the View canvas using existing viewer permissions.
5. Package reviewed source again using the allowlist in the Authoring and publishing reference linked from the skill. Keep this new archive and bundle unchanged for retries. Re-read `islo view get VIEW_UUID` immediately before publishing and reconcile changes since export. Publish to the same UUID with that current revision and a new stable request UUID:

   ```bash
   islo view build --directory recovered-view/source/dist --bundle-output /tmp/edited-view.json
   islo view publish VIEW_UUID --input /tmp/edited-view.json --source-archive /tmp/source.tar.gz --revision CURRENT_REVISION --request-id NEW_STABLE_UUID
   ```

6. Report the exported publication UUID and observed revision, then the new publication/revision and `/views/VIEW_UUID` link. Exporting and publishing grant no new owner or viewer capabilities. Scope expansion still needs owner approval outside the sandbox; runtime writes still need trusted host confirmation.

## Historical exports and conflicts

Select a retained publication with `islo view export VIEW_UUID --publication-id PUBLICATION_UUID --directory historical-view --include-source`. All downloads are pinned to that selected UUID even if the active publication changes. Its provenance/configuration describe that publication; `export.json` also records current View metadata. Historical export does not roll back the View or restore old approvals.

If publication returns a stale-revision conflict, get the View again and export its new active publication into another empty directory. Compare and reconcile the other publisher's changes, rebuild and preview, then publish with the newly observed revision and a new request ID. Never silently overwrite or simply bump the revision on the stale candidate. After a lost response, retry the identical request with its original revision, request UUID, runtime and exact archive bytes; do not generate a new request until the prior outcome is resolved.

## Legacy or unavailable source

`source.state = unavailable` and `source_restored = false` are explicit runtime-only results, including when `--include-source` was requested. Runtime-only export is also available without that flag:

```bash
islo view export VIEW_UUID --directory runtime-only
```

This keeps runtime and provenance for review, but compiled JavaScript is not the original React project. Recover the matching original project from durable storage (for example a repository commit or saved project archive), check it against the exported runtime, then follow the rebuild/preview workflow. If it cannot be recovered, author a replacement implementation for review before publishing it to the same UUID. Do not claim exact source recovery or create another View automatically.

## Safe restoration

The CLI validates the entire source archive and its reported digest/size before writing export files. It bounds expansion and entry/file sizes, rejects unsafe paths, links, special entries and conflicts, and creates regular files without restoring executable/setuid permissions. The destination must be empty and cannot itself be a symlink; existing files are never overwritten. On rejection, keep the current publication and the untrusted archive for review, correct the source package at its origin, and retry into an empty directory. Do not bypass validation with `tar -x` or execute extracted files automatically.
