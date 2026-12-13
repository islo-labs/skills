# Factory Machines

## What a Machine is

A Machine is the ready-to-work computer every Agent runs on. You describe it once:
- the repositories to check out
- capabilities such as `docker` or `browser-use`
- an Environment with settings and secrets
- a gateway profile listing which outside hosts, such as provider APIs and MCP servers, it may reach

Islo builds that description into a versioned snapshot. The repositories are checked out, toolchains installed, and builds and tests verified.

Each Line stage, and each chat, then gets its own sandbox started from that snapshot. Every run starts with the same prepared setup, isolated from other runs. Nothing a run does changes the Machine. To change the Machine, update it and build a new version.

A Machine is a copy of your development setup, not of production. Production data is reached from the sandbox through read-only connections that the gateway allows, such as MCP servers for logs, traces, incidents, or analytics. See [incident-triage](../lines-good-examples/incident-triage.line.toml) and its [telemetry Agent](../lines-good-examples/telemetry-investigator.agent.toml). When a Line must write to a production tool, for example posting an incident update, give that write to a separate Agent on a separate Machine whose gateway profile has one narrowly scoped write rule, as [incident-poster](../lines-good-examples/incident-poster.agent.toml) does. Every Agent on a Machine gets all of that Machine's gateway rules, so a write rule on a shared Machine would also reach the investigating Agent. Production deploy credentials do not belong on a Machine that Agents use.

A Factory Machine is a Factory resource with its own version build. Islo runs each build through a product-managed Line. You do not create its `line.toml` or `job.toml`, and you do not use the line creation workflow. Use `islo factory machine`.

An agent that is only creating, updating, building, or deleting a Machine uses the commands below. It does not discover components and it does not post questions. The product Author does that during the build. The separate [Machine Author contract](machine-author.md) grants permission to the product Machine Author only.

## Commands

Check the installed CLI before choosing flags:

```bash
islo factory machine --help
islo factory machine create --help
islo factory machine update --help
islo factory machine build --help
islo factory machine delete --help
```

Check the resolved Factory with `islo factory current`. If it is not the intended Factory, pass `--factory KEY|UUID` to each Machine command or select the intended Factory with `islo factory set KEY --project`. Then use the Machine name:

```bash
islo factory machine list
islo factory machine create <name> --repo <git-url> --capability docker
islo factory machine get <name>
islo factory machine update <name> --vcpus 4 --memory-mb 4096
islo factory machine build <name>
islo factory machine build <name> --update-components
islo factory machine delete <name>
```

`create` starts the first build and runs Author, so component files can be written. `build` alone refreshes the snapshot and skips Author. `build --update-components` runs Author again. `update` saves the spec; only changes listed in the Updates and builds table start a build. A repository or environment edit starts a build that runs Author. A capability, vCPU, memory, or disk-size edit starts a refresh build without Author. A lifecycle or gateway-profile edit on a ready Machine publishes a new template version without a build. Use `get` to inspect the spec and latest build after an operation. Wait for a published usable version before dependent Agents run after any change that starts a build. If the API returns 404 for Machine commands, `factory-machine-v1` may be disabled for the tenant; there is no skill-side feature flag.

`delete` removes the Machine and frees its name. Saved snapshots stay. A running build returns 409 and deletes nothing. The command asks for confirmation in a terminal; `--force` skips it.

A Machine refresh schedule belongs to its Machine spec, not a line `[trigger]`. Set it with `--schedule` on `create` or `update`, and disable it with `--schedule-off` on `update`. A refresh checks repository revisions and starts a new build only when they change. Editing the schedule does not start a build.

## Machine Author

Only the product Machine Author must read [machine-author.md](machine-author.md) before discovering components or writing their contracts. Chat uses the lifecycle and readiness guidance below.

## Build lifecycle

When `update_components` is true, the build runs **Prepare**, then **Author**, then **Finalize**. Otherwise it runs **Prepare**, then **Finalize**.

1. **Prepare** runs `islo machine prepare --spec <file|->` as the sandbox user. The command validates the schema-1 spec, prepares every registered repository, and generates `/tmp/islo-machine-context.toml`. A separate privileged step installs that document at `/etc/islo/machine.toml` with mode `0644`, so repository files remain user-owned.
2. **Author** reads CI workflows and AGENTS.md files, prefers units CI builds or tests, keeps existing definitions selected, and offers only newly discovered modules using the inclusion rule above. Docs-only modules stay unselected unless required by a selected module. At verify, it asks the goals question once before any boot. Unavailable required secrets and credential blockers stop the run with a blocked report. Non-sensitive configuration decisions use the question loop before the dependent verb. Other unresolved suite failures and configuration or lifecycle decisions go into the allowed end-of-work batch. The manager parks the run and later resumes the same Author session with the answers passed through. Author can repeat this question loop. It runs `islo machine edit`, writes the contract, exercises it, reports each result, and opens or updates pull requests for changed repositories.
3. **Finalize** copies `/etc/islo/machine.toml` to `/tmp/islo-machine-context.toml`, runs `islo machine prepare --from-context` against that copy, and installs the result with `sudo install -D -m 0644` back to `/etc/islo/machine.toml` before `islo machine verify`. The installed file is root-owned, so the sandbox user cannot rewrite it directly. Finalize saves the snapshot and deletes the build sandbox after verification passes. Prepare returns each checkout to its recorded default commit, detached, and places newer manifest in `.islo-pending/`. At `verify`, verification checks `manifest.toml`, component definitions, image and capacity requirements, required environment names, the repeated component lifecycle, clean Git state before and after lifecycle execution, and declared targets on each repeated verification run. If validation fails, Finalize publishes the bounded structured report, does not save a snapshot, and keeps the sandbox for diagnosis.

Machine repository entries use stable `MachineRepo.key` values for component and cross-repository references. This key contract applies to Machine repositories. Do not assume that generic Git sources have stable keys.

A build runs Author only when the line param `update_components` is true. The Web API reserves a new `manifest_revision` for every Author run, including one after a failed build. Prepare leaves every checkout detached at the default branch commit. When `islo/<machine>` has a newer revision, it copies that branch's `.islo/<machine>/` tree to `/etc/islo/pending/<repo-key>/<machine>/` and `<checkout>/.islo-pending/<machine>/`. The working copy is excluded through `.git/info/exclude`, so Factory job commits cannot include those files. The first revision and a repository or environment edit pass true. A later rebuild passes false and skips Author unless the person chooses "Rebuild and update components" or passes `--update-components`. A capability, vCPU, memory, or disk-size edit and a scheduled refresh pass false.

Prepare reads `manifest.toml` from the default branch and from `islo/<machine>` for each repository. A missing branch or branch file leaves the default manifest in use. A higher branch revision wins unless it exceeds the highest reserved revision. An equal or lower branch revision leaves the default manifest in use, including after squash merges and later default-branch edits. Builds never query GitHub pull request state. A branch that differs from the default manifest without a higher revision is stale and fails verification.

Component discovery selects either `.islo/<machine>/` or `.islo-pending/<machine>/` as one tree per repository. The higher `manifest.toml` revision wins; equal revisions select `.islo/`. Discovery never mixes files from the two directories.

The Author is the only writer of `islo/<machine>`. Factory job agents must not edit `.islo-pending/`, because their edits cannot be committed. Report a broken lifecycle script in the job summary so an update-components build can fix it.

## Local workspace commands

Use the same deterministic verification as Finalize when authoring or diagnosing a Machine:

```bash
cp /etc/islo/machine.toml /tmp/islo-machine-context.toml
ISLO_MACHINE_CONTEXT=/tmp/islo-machine-context.toml islo machine prepare --from-context
sudo install -D -m 0644 /tmp/islo-machine-context.toml /etc/islo/machine.toml
islo machine verify
islo machine verify --output json
islo components status --output json
```

Keep `islo components ...` for lower-level graph and lifecycle troubleshooting. `islo machine verify` checks the installed Machine level and exits non-zero when its schema-1 report has `passed: false`. The JSON report includes `level` and only the component steps run at that level. Status and verify report the manifest source, branch, commit, and revision for each repository and component in text and JSON. If the pending working copy is missing, they restore it from `/etc/islo/pending` and report the restore. They report a modified pending working copy without overwriting it, and fail if the authoritative copy is also missing.

The prepare spec contains `schema`, `mode`, `machine_id`, `machine_name`, `repositories`, `capacity`, `manifest_branch`, and the highest reserved `manifest_revision`, plus optional `level` and `component_overrides`. Repository entries contain `key`, `repo_url`, and `checkout_path`. Capacity contains `capabilities`, `vcpus`, `memory_mb`, `disk_gb`, and `image`. Repository URLs may use HTTPS, `ssh://`, or SCP-style SSH such as `git@github.com:owner/repository.git`, but cannot embed passwords or HTTPS credentials. Checkout paths must be non-overlapping physical children of `/workspace` without symlinked ancestors, and keys must be unique.

The installed schema-1 context excludes repository URLs and credentials. It records the reserved manifest revision and, for each repository, the default commit, manifest source and commit, and selected revision. Prepare with `--from-context` compares the default, remote branch, and local branch revisions without using a spec file. It keeps the recorded default commit and the highest-revision manifest. It stops on uncommitted changes and preserves install and build output. In a sandbox, give it `ISLO_MACHINE_CONTEXT=/tmp/islo-machine-context.toml` and install that file over `/etc/islo/machine.toml` with sudo. The installed file is root-owned, so the sandbox user cannot replace it directly. Do not hand-edit the context or depend on temporary spec files.

## Verification levels

The prepare spec and installed context may contain `level`: `source`, `build`, or `verify`. An omitted level means `verify`. Prepare copies the level into `/etc/islo/machine.toml`; verify reads it there without a level flag. `islo components status` also grades component completeness against the installed level.

| Level | Required files | `islo machine verify` |
|---|---|---|
| `source` | Registered Git checkouts only; no `.islo` directory or components required | Checks that registered checkouts are present at their recorded default commits and clean. Runs no component lifecycle steps. |
| `build` | A `manifest.toml` in each contributing repository, with a non-empty combined active set; each active component has `component.toml`. `verification_targets` may be empty. | Runs `install`, then `build`, in dependency order. Those entrypoints are optional. Author separately writes and runs `test` after install and build when CI or repository docs and code provide tests; build-level `islo machine verify` does not run tests. A driver does not need `start`, `start-verification`, `health`, `stop`, or `status` to be complete at this level. |
| `verify` | The full Machine contract, including at least one verification target across repositories and driver runtime entrypoints | Runs the full lifecycle, starting every active driver in `depends_on` order, with repeated start and verification checks. A test runs only when its entrypoint exists, including for passive modules; passive runtime actions are skipped. |

The optional `component_overrides` spec map uses `repo:name` keys with `included` and `level` fields. A component level cannot exceed the Machine level. The current CLI parses and validates this map; per-component application is separate work.

## Runner image requirement

Any new runner image visible to Jobs must put a compatible `islo` CLI on `PATH` at `/usr/local/bin/islo`. Machine Jobs must not self-update or use a hardcoded home-local binary.

## Updates and builds

| Change in `update` | Starts a new build? |
|---|---|
| Repositories (`--repo`, `--clear-repos`) | Yes |
| Environment (`--environment`, `--clear-environment`) | Yes |
| Capabilities (`--capability`, `--clear-capabilities`) | Yes |
| Disk size (`--disk-gb`) | Yes |
| vCPUs (`--vcpus`) or memory (`--memory-mb`) | Yes |
| Lifecycle or gateway profile | No; a ready Machine publishes a new template version |
| Refresh schedule or timezone | No |

Repeat `--repo` or `--capability` for multiple values. On update, supplying either replaces the entire corresponding list; include all values to keep, or use `--clear-repos` / `--clear-capabilities` to empty it. Lifecycle, environment, gateway, and schedule edits can be made with their `update` flags; check `islo factory machine update --help` for the current names and clear options. Use `build` when a new version is wanted without a spec change. Jobs keep using the last published version until that build succeeds.

## Outcome in chat

Follow [creation outcomes](chat-embeds.md#creation-outcomes) after a successful Machine create/deploy.
A build may still be running; readiness requires a usable published version.
