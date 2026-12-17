# Islo Skills

Agent skills and plugin metadata for working with [Islo](https://islo.dev), the sandbox and automation platform for AI coding agents.

This repo teaches coding agents how to use Islo for:

- **Factory lines**: Agent-only multi-stage orchestration with typed transitions, integration triggers, and `islo factory line-run` controls
- **Devin automation migration**: read-only exports and behavior-based Islo Line drafts with resource reuse, capability checks, and explicit write approval
- **Run surfaces**: publish knowledge documents, media, live web interfaces, and terminals in line runs
- **Views**: author and publish tenant-owned web applications with `islo view`, including the runtime SDK and approval boundaries
- **Windows desktop apps**: run, drive (by UI Automation element or coordinates), screenshot, and record GUI apps in Windows sandboxes with `islo-desktop` and agent-desktop
- **Harness and model selection**: pair Codex / Claude / Cursor to the matching catalog and host (not one shared model list)
- **Jobs**: maintenance of existing Jobs or `job.toml` only when explicitly requested; no fallback for new Lines
- **Webhooks**: lower-level HTTP event ingress and egress
- **Knowledge**: tenant memories, skills, and rules for agent steps
- Sandbox lifecycle: create, connect, exec, pause, resume, stop, delete, snapshots, sharing
- Built-in agents: Claude Code, Cursor agent, and Codex inside Islo sandboxes
- Gateway integrations: GitHub, GitLab, Slack, Islo inference, and provider credentials without copying tokens into the sandbox
- SDK usage: programmatic integrations with the generated Islo SDKs

For runnable automation templates, use [`islo-labs/islo-agents`](https://github.com/islo-labs/islo-agents). That repo contains concrete GitHub Actions wrappers, `job.toml` manifests, prompts, and the shared agent harness for PR review, CI babysitting, E2E verification, and task execution.

## Install

### Generic Skills installer

```bash
npx skills add islo-labs/skills
```

### Cursor

Cursor discovers this repo through `.cursor-plugin/marketplace.json`. Install it through Cursor's plugin marketplace flow, or point a local plugin install at this repo while developing.

The plugin includes an MCP server entry for the Islo docs:

```text
https://docs.islo.dev/_mcp/server
```

### Claude Code

Add the marketplace and install the plugin:

```text
/plugin marketplace add islo-labs/skills
/plugin install islo@islo-plugin
```

For local development, point Claude Code at the plugin root:

```text
plugins/islo
```

### Codex and other agents

Agents that support the common plugin layout can load `plugins/islo`. Agents that only support skills can install with `npx skills add` and configure the docs MCP server manually:

```json
{
  "mcpServers": {
    "islo-docs": {
      "url": "https://docs.islo.dev/_mcp/server"
    }
  }
}
```

## Contents

The plugin ships these skills:

```text
plugins/islo/skills/
├── migrate-devin-automations/ # TASK skill: export Devin automations into reviewed Line drafts
│   ├── SKILL.md
│   ├── references/           # inspection, semantic mapping, sanitized Ricco worked example
│   ├── scripts/              # GET-only deterministic Devin v3 exporter
│   └── tests/                # offline mocked API tests and mapping fixtures
├── integrations/             # Check provider connections and use connected providers
│   ├── SKILL.md
│   └── references/           # GitHub, GitLab, Linear, and provider environment variables
├── islo-getting-started/     # Find the next step toward a first run
├── islo-create-lines/        # Design and create Agent-based Lines
│   ├── SKILL.md
│   ├── references/           # design, creation, quality, manifest, triggers, Agents
│   ├── lines-good-examples/
│   ├── lines-bad-examples/
│   └── scripts/              # validate_commands.sh, validate_examples.sh (all moved content)
├── islo-line-runs/           # Find, inspect, and recover runs
├── islo-machines/            # Machine lifecycle and readiness
├── islo-chat-cards/          # Drafts, setup, resources, and outcomes
├── islo-jobs/                # Explicit existing Job maintenance
├── line-manager-recovery/    # TASK skill: Line Manager policy for failed stages
│   └── SKILL.md              # read by the Line Manager on stage failures
├── surfaces/                 # TASK skill: publish knowledge and live interfaces
│   ├── SKILL.md              # router
│   └── references/           # readiness, media embeds, and self-contained HTML
├── views/                    # TASK skill: author and publish tenant-owned Views
│   ├── SKILL.md              # target selection, workflow, security rules
│   └── references/           # build and publish, runtime SDK and capabilities
└── platform/                 # REFERENCE skill: Islo infrastructure
    ├── SKILL.md
    └── references/           # sandboxes and snapshots, gateway integrations,
                              # webhooks and SDK, knowledge
```

Each SKILL.md is a router that loads a focused reference only when the task needs it.

## Updating skills in sandboxes

Skills are baked into the `islo-runner` image at build time and seeded into the workspace on first boot. Pushing to this repo does **not** automatically update existing sandboxes.

To ship updates:

1. Merge changes to `islo-labs/skills` on GitHub.
2. Rebuild `ghcr.io/islo-labs/islo-runner:latest` (daily cron or manual `workflow_dispatch` in bear-agent).
3. New sandboxes get the updated skill on first boot.

To update an existing sandbox manually:

```bash
cd /workspace
npx skills add islo-labs/skills -y --copy --all
```

## Development

Keep each SKILL.md a lean router and move details into one-level reference files. CI runs these; run them locally before publishing:

```bash
python3 scripts/validate_skill_structure.py
python3 scripts/test_validate_skill_structure.py
python3 scripts/validate_agent_only_lines.py
python3 scripts/test_agent_only_lines.py
python3 scripts/validate_manifest_shapes.py
python3 scripts/validate_integration_guidance.py
python3 scripts/test_integration_guidance.py
python3 scripts/validate_surfaces_skill.py
python3 scripts/test_validate_surfaces_skill.py
python3 -m unittest discover -s plugins/islo/skills/migrate-devin-automations/tests -p 'test_*.py' -v
bash scripts/sync_plugin_manifests.sh --check
bash plugins/islo/skills/islo-create-lines/scripts/validate_commands.sh
bash plugins/islo/skills/islo-create-lines/scripts/validate_examples.sh
```

The canonical plugin manifest is `plugins/islo/.claude-plugin/plugin.json`; edit it and run `scripts/sync_plugin_manifests.sh` to refresh the per-platform copies.

### Writing skills

- Frontmatter `name` must match the skill folder, use lowercase letters, digits and hyphens, and contain at most 64 characters. `description` must be nonempty and at most 1024 characters.
- Keep `SKILL.md` to 500 lines or fewer. Link every file under the skill's `references/` directly from `SKILL.md`; a reference must not link to another reference in the same skill.
- References over 100 lines need a table of contents in the first 30 lines: use a “Contents”, “Table of contents”, or “On this page” heading with section links, or an inline `Contents:` list of links.
- Relative Markdown links and `#anchors` must resolve. The checker supports inline/image links and reference-style links, and ignores fenced code and external or site-rooted URLs.
- Avoid these filler words and phrases outside fenced code (case insensitive): “seamless”, “robust”, “leverage”, “delve”, “comprehensive”, “crucial”, “it's important to note”, “in order to”, and “please note”.

`scripts/skill_structure_baseline.json` records existing violations, including repeated occurrences. New violations fail CI. When fixing a listed violation, remove its matching entry; stale entries also fail CI. Keep the baseline shrinking rather than adding entries for new work.

CI runs the structure checker and unit tests in the `manifests` job.

## Release

1. Bump `version` in `plugins/islo/.claude-plugin/plugin.json` and sync the copies.
2. Merge to `islo-labs/skills` on GitHub.
3. Rebuild `ghcr.io/islo-labs/islo-runner:latest` so new sandboxes ship the new skills (the installed cache lags until this happens).
