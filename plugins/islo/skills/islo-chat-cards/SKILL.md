---
name: islo-chat-cards
description: Render Islo outcomes, run links, setup/connect forms, Line drafts, and resource cards in Agent chat. Use when showing an Islo object or guiding browser setup.
---

# Show Islo cards

Write a Markdown link alone in its own paragraph to request a card. Inline links, several links in a paragraph, and list-item links stay badges; blank lines between list items do not request cards. Links without `view`, `view=chip`, unsupported views, and external URLs remain ordinary references. A card reads an existing object; it does not create resources, ask a new question, or grant permission to act. Keep the saved Agent prompt unchanged when launching a chat.

Use tool-returned IDs and names (or an explicit user-supplied chat URL/ID); URL-encode path segments and filter values. For several sandboxes or Agents, use a list instead of a stack of cards. Do not post a card for the current chat or use a Line run ID as a chat ID.

## Factory-key resolution

Always use explicit `/factories/FACTORY_KEY/...` routes for Factory objects. Resolve the object's Factory with `islo factory current --factory KEY_OR_UUID --output json` using the same Factory selection as the object operation; read `factory.key`. Select its owning Factory even when it differs from the surrounding chat. Never emit legacy singular-Factory URLs, substitute a UUID for the key, or guess from conversation context. The CLI does not print an app URL; build it from that key and the URL-encoded name.

If lookup fails, preserve a known explicit URL as a badge without `view` or with `view=chip`; do not request a card or guess a key. With no known explicit URL, describe the run in text until its Factory is identified. Environments, gateway profiles and integrations are tenant-scoped and have no Factory prefix. Chat URLs keep their documented `/factories/agent/chat/CHAT_ID` shape.

## References

| Need | Read |
|---|---|
| <a id="outcomes-and-runs"></a>Creation outcomes, run questions, and list filters | [outcomes-and-runs.md](references/outcomes-and-runs.md) |
| <a id="setup-and-connect"></a>Integration connect gate, MCP, gateway, and environment setup | [setup-and-connect.md](references/setup-and-connect.md) |
| <a id="drafts"></a>Line draft JSON and revision display | [drafts.md](references/drafts.md) |
| <a id="resources"></a>Supported resource and run card routes | [resources.md](references/resources.md) |
