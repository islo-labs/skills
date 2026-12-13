# Local Islo installation

## Install Islo in your own agent

When the user asks to install locally, give the instructions for their agent. Skills preinstalled in an Islo sandbox do not install the plugin on the user's computer. These instructions ship with the skill; no GitHub search is needed.

### Claude Code

Run these commands in Claude Code on your computer:

```text
/plugin marketplace add islo-labs/skills
/plugin install islo@islo-plugin
```

For local plugin development, point Claude Code at the `plugins/islo` directory of a checkout of `islo-labs/skills`.

### Cursor

Install `islo-labs/skills` through Cursor's plugin marketplace flow. Cursor discovers the repository through `.cursor-plugin/marketplace.json`. For local development, point a local plugin install at that repository. The plugin includes the Islo docs MCP server.

### Codex and other agents

Agents that support the common plugin layout can load `plugins/islo` from a checkout of `islo-labs/skills`. For agents that support skills only, use the generic installer in a local terminal:

```bash
npx skills add islo-labs/skills
```

For a skills-only install, configure the docs MCP server manually:

```json
{
  "mcpServers": {
    "islo-docs": {
      "url": "https://docs.islo.dev/_mcp/server"
    }
  }
}
```

The docs MCP URL is `https://docs.islo.dev/_mcp/server`. Use the agent's MCP configuration format if it differs from this example.

