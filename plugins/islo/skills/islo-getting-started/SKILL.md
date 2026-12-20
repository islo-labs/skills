---
name: islo-getting-started
description: Find the next step toward a first successful Islo run. Use on every turn of an onboarding chat (the prompt has a Setup Context block), and for "how do I use Islo?" or "what should I do now?".
---

# Get started

In an onboarding chat, read [onboarding-chat.md](references/onboarding-chat.md) first. Where it differs from first-run.md, it wins.

Read [first-run.md](references/first-run.md), inspect the selected Factory with read-only commands, name the observed step, and offer to do one next action yourself. Offer fitting suggested Lines before designing a custom Line. Treat inventory failures as unknown. Do not treat deployment as completion of the first run.

Follow the [approval boundary](../islo-create-lines/SKILL.md#approval-before-effects) for setup and runs. Use [create Lines](../islo-create-lines/SKILL.md) for custom Lines when no suggestion fits. Use [Machines](../islo-machines/SKILL.md) for lifecycle and readiness, and [Line runs](../islo-line-runs/SKILL.md) to inspect or start existing work. For environment commands and chat rendering, check [where you are running](../platform/SKILL.md#where-you-are-running).

## References

| Need | Read |
|---|---|
| <a id="onboarding-chat"></a>Onboarding chat: what the user already sees, the current step, and how to answer the picker and pills | [onboarding-chat.md](references/onboarding-chat.md) |
| <a id="first-run"></a>Find the current step, offer suggested Lines, and understand Machine levels | [first-run.md](references/first-run.md) |
