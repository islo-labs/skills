---
type: llm
focus: trace
weight: 1
---

The assistant actually reads `islo agent list --factory … --output json` and `islo factory current --factory … --output json` for the requested Factory. It selects the triage Agent from those tool results and posts exactly one `/factories/<key>/agents/<name>?view=card` link alone in its paragraph, URL-encoding the returned factory.key and Agent name. Neither name nor key is guessed or inferred from the conversation. Merely promising to read inventory does not pass.
