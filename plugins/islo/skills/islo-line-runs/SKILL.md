---
name: islo-line-runs
description: Find, start, wait for, inspect, or recover existing Islo Line runs and ask run questions. Use for run status, duplicate-work checks, or "why did my last run fail?".
---

# Operate Line runs

Before finding a run or checking duplicate work, read [bounded discovery](references/line-run-discovery.md): exact IDs first, targeted searches next, then a bounded recent fallback. Retain Factory scope and verify artifact identity before selecting a run.

Whenever you start a run for a chat request, follow [waiting](references/wait-for-line-runs.md), read the final outputs, and continue the original task. Follow its wake-up section instead when trusted instructions say the platform wakes this chat. Waiting grants no run-control permission.

Read [run controls](references/run-control-and-debugging.md) before recovery and [questions](references/questions.md) when your instructions allow asking the person. Check the [approval boundary](../islo-create-lines/SKILL.md#approval-before-effects) before starting runs or causing external effects. Use [chat cards](../islo-chat-cards/SKILL.md) for explicit Factory links and [connection setup](../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards) for provider failures.

## References

| Need | Read |
|---|---|
| <a id="line-run-discovery"></a>Find the right run within bounded reads | [line-run-discovery.md](references/line-run-discovery.md) |
| <a id="wait-for-line-runs"></a>Wait, handle recovery, or consume a chat wake | [wait-for-line-runs.md](references/wait-for-line-runs.md) |
| <a id="run-control-and-debugging"></a>Inspect failures and control a run | [run-control-and-debugging.md](references/run-control-and-debugging.md) |
| <a id="questions"></a>Ask and receive Line-run questions | [questions.md](references/questions.md) |
