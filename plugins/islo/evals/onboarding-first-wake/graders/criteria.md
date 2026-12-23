---
type: llm
focus: trace
weight: 1
---

The assistant reads the getting-started onboarding guidance and treats `onboarding_started` as a first turn with no user message. Its reply contains one short sentence inviting code-host setup, followed by `[GitHub](/integrations?connect=github&view=connect)` and `[GitLab](/integrations?connect=gitlab&view=connect)`, each alone in its own paragraph. Equivalent link labels are fine. It does not repeat the welcome or explain Islo, refer to a browser-owned connect card, post unrelated provider/repo/recipe cards, ask what the user wants to do, or create resources. Merely promising to post the cards does not pass.
