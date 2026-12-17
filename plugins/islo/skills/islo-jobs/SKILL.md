---
name: islo-jobs
description: Maintain an existing Islo Job or job.toml when explicitly requested. Use islo-create-lines for new automation workflows.
---

# Maintain existing Jobs

Load these references only when the user explicitly asks to maintain an existing Job or `job.toml`. Inspect the saved Job and installed `islo schema job --short` before editing, validate before deploy, and preserve its existing Line binding where relevant.

For new automation, follow [create Lines](../islo-create-lines/SKILL.md#agent-only-lines). Apply its [approval boundary](../islo-create-lines/SKILL.md#approval-before-effects) and the [connection gate](../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards) to Job changes and verification. Use [chat cards](../islo-chat-cards/SKILL.md) for deployment outcomes.

## References

| Need | Read |
|---|---|
| <a id="job-manifest"></a>Edit and validate Job manifests | [job-manifest.md](references/job-manifest.md) |
| <a id="standalone-jobs"></a>Maintain standalone Jobs and their schedules | [standalone-jobs.md](references/standalone-jobs.md) |
| <a id="harness-models-knowledge"></a>Job harness/model pairing and declarative Knowledge | [harness-models-knowledge.md](references/harness-models-knowledge.md) |
