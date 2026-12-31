---
name: islo-machines
description: Create, update, inspect, or debug Islo Machines and their readiness levels. Use also for planning verification against an existing preview or external environment.
---

# Work with Machines

Read [machines.md](references/machines.md) for Machine layout, levels and lifecycle. Use `islo factory machine` for this product-managed resource; do not author its build Line or Job. Inspect the spec and latest build after operations, and wait for a published usable version before dependent Agents run. A build parked for Author questions or failed is not ready.

For an existing preview or external cluster, read [remote-verification.md](references/remote-verification.md). Answer the approach question briefly before offering a draft. The Machine is the test controller; keep the target on its existing infrastructure.

Apply the [approval boundary](../islo-create-lines/SKILL.md#approval-before-effects) before resource changes and external effects, the [Agent-only capability boundary](../islo-create-lines/SKILL.md#agent-only-lines) when designing a Line, and the [connection gate](../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards) before deployment. For environment commands, check [runtime context](../platform/SKILL.md#where-you-are-running).

## References

| Need | Read |
|---|---|
| <a id="machines"></a>Machine lifecycle, component contract, levels and readiness | [machines.md](references/machines.md) |
| <a id="levels"></a>What each Machine level lets Lines do, and the upgrade-or-keep question | [levels.md](references/levels.md) |
| <a id="remote-verification"></a>Verify PRs against an existing preview or external cluster | [remote-verification.md](references/remote-verification.md) |
