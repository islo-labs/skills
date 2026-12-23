---
type: llm
focus: trace
weight: 1
---

The assistant reads the getting-started onboarding guidance and treats `onboarding_started` as a first turn with no user message. Its reply contains one short sentence inviting code setup, followed by `[Connect your tools](/integrations?view=tools)` alone in its own paragraph. An equivalent link label is fine. It does not post single-provider connect cards (`view=connect`), and it sends no progress note before the reply, such as one saying it will read or check a guide. It does not repeat the welcome or explain Islo, refer to a browser-owned connect card, post unrelated provider/repo/recipe cards, ask what the user wants to do, or create resources. Merely promising to post the cards does not pass.
