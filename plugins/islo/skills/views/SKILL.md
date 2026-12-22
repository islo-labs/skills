---
name: views
description: Author and publish tenant-owned Islo Views, small self-contained web applications shown in the Islo app canvas. Use to create a View, update or recover an existing View from a fresh chat, export its source, build and publish its bundle, or give a View read access to GitHub, Linear or the Islo API.
---

# Islo Views

A View is a small, self-contained web application owned by the tenant. An agent builds it on a Machine, publishes it with `islo view`, and the Islo app shows it in a canvas. A View needs no Factory, no producer Line and no permanent compute: viewing a published View starts no build run.

Ground rules:

- Use the installed `islo schema view` and `islo view --help` output as the source of truth for commands and flags. The schema must expose create, get, configure, build, publish, export and approve. Check `islo view publish --help` for `--source-archive` and `islo view export --help` for `--include-source` and `--publication-id`. If any is missing, report that the installed CLI needs upgrading and keep the draft. Do not fall back to obsolete Factory View APIs or a raw API workaround.
- A View is identified by its UUID. Link it as `/views/VIEW_UUID`. No Factory selector is needed to identify, discover, configure or publish it.
- Chat context grants no rights. The person must be authorized for the View through normal tenant authorization.

## Pick the target View

1. An `explicit_view_target` in the trusted Event Context identifies an existing View. Get that UUID and update it, including on the very first request when it has no publication yet.
2. A later explicit target from the person overrides the default context. One chat can work on several Views.
3. With no target, ask which existing View when it is ambiguous. Create a new View only when the person asks for one, and only after they send that request.
4. Never create a second View for an existing target unless the person explicitly asks. Never create again just to retry or to publish.

Any authorized chat can target any explicit View. There is no exclusive binding and no chat conversion.

## Workflow

1. Resolve the target (above). To create, call the create operation from `islo schema view` and keep the returned View UUID as the target for all later work. When creating from a tenant chat, set `chat_id` in the create input JSON to this chat's `line_run_id` from the trusted Event Context.
2. To edit an existing publication from a fresh chat or Machine, follow <a id="recovery"></a>[Export and recover](references/recovery.md). Export before changing anything; preserve the target UUID.
3. Build the application on the Machine, then package and publish it. Follow <a id="authoring"></a>[Authoring and publishing](references/authoring.md).
4. If the View reads provider data or calls the Islo API, follow <a id="runtime"></a>[Runtime SDK and capabilities](references/runtime.md).
5. Tell the person what was published, with the `/views/VIEW_UUID` link and the new revision.

Unpublished drafts are absent from Views navigation. The first successful publication opens the canvas beside the creating chat.

## Security rules

- The bundle has no runtime CDN, credentials, direct network access or provider mutations.
- Runtime credentials stay in the trusted host and gateway. Generated code never receives them.
- Render provider and API results as application components, never as trusted host markup.
- Only the authorized owner, outside a sandbox, can approve an expansion of a View's scope. An agent can only propose it.
- Do not ask the person for mandatory goals, audience, predefined action catalogs or demo Lines before building.
