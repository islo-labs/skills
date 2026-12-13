---
name: views
description: Create and update tenant-owned Islo Views, accessible application bundles, revisions, publication, provider reads, and owner-approved API actions. Use when a chat targets or requests a View.
---

# Tenant-owned Views (views/2)
Inspect `islo schema view` before authoring. It must expose create, get, configure,
build, publish and approve. If missing, report that the installed CLI needs upgrading
and retain the draft; do not use obsolete Factory View APIs or an ad-hoc raw API workaround.

## Target and ownership

An explicit_view_target in trusted event context identifies the existing View. Get that
UUID and update it, including on the very first request when it has no publication.
Never create a second View for an existing target unless explicitly requested. A later
explicit target from the person overrides the default context; one chat can work on several
Views. Without a target, ask which existing
View when ambiguous; create only when requested. Any authorized chat can target any
explicit View; no exclusive binding or chat conversion. Chat context grants no rights.
Views belong to the tenant. Link /views/VIEW_UUID; no Factory selector or Factory context
is needed for identity, discovery, configuration or publication. Authoring reuses the
current user's chat Machine/default selection, validated by normal chat authorization.
When creating a View from this chat, set chat_id in the create input JSON to this
chat's line_run_id from trusted Event Context. Create only after the person explicitly
sends their request. Retain the returned View UUID as the target for subsequent work;
never create again just to publish or retry. Unpublished drafts are absent from Views
navigation. The first successful publication opens the canvas beside this chat.

## Revision-safe publication

Use stable request UUIDs across retries and current revisions for configure/publish.
Successful publication advances the View revision atomically. Use the returned revision
for the next edit/publication; an identical retry keeps its ORIGINAL revision, request ID
and content. Competing publishers using an old observed revision must re-read after conflict.
Re-read conflicts before proposing changes. Do not silently overwrite another edit.

## Application bundle

Build a self-contained accessible application on the Machine: dist/index.html markup,
dist/app.js bundled IIFE (React and dependencies compiled in), dist/style.css, optional
dist/assets.json mapping names to {media_type,data} base64 assets. Reference local assets
as islo-asset:NAME in markup/CSS. No runtime CDN, credentials, direct network, or provider
mutations. Initial markup is sanitized; application code/styles are separate bundle fields.
`islo view build --directory dist --bundle-output /tmp/view-bundle.json` validates/packages output.
`islo view publish UUID --input /tmp/view-bundle.json --revision N --request-id UUID`
publishes atomically to the SAME View. No pre-existing publisher or permanent producer
compute is required. Failed uploads leave last-good intact; viewing starts no build run.

## Provider reads and API actions

Generated applications use window.Islo.provider(provider,path,{method,query,body}) for
approved GitHub/Linear reads, receiving {status,data,error} structured results. Query/body
for provider requests are strings. Render results as application components, never as
trusted host markup. Runtime credentials stay in the trusted host/gateway.
Use window.Islo.request(method,canonicalRelativeApiPath,{query,body}) for generic Islo API
requests. Query is a string map, body JSON. Only explicitly opted-in public operations
within owner-approved method/route-template/resource/schema bounds are available. For
example GET /factories/KEY/lines and POST /factories/KEY/lines/NAME/runs. Execution resources
retain their actual Factory permissions. Writes require a host-owned confirmation bound
to the effective parameters and actual execution identity, expiry and current publication.
An agent or application can propose profile_id and api_capabilities through configure;
only the authorized owner outside a sandbox can approve scope expansion.
Static/provider-read Views need no API capabilities. A simple request can be implemented
directly; goals, audience, action catalogs and demo Lines are optional design context,
not prerequisites.
