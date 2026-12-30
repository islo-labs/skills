# Machine levels for Lines

Inspect the Machine's level and latest build before explaining what its Lines can do. A source checkout alone does not establish test or runtime readiness.

| Machine level | What it prepares for your Lines |
|---|---|
| `source` | Repository checkouts for editing code and opening PRs. |
| `build` | Installs and builds every repository's dependencies and connects the repositories so Agents can build and run tests. |
| `verify` | Also starts the app and checks it end to end in the sandbox. |

For file requirements and readiness, read [Machines](../SKILL.md#machines), under Verification levels. For an app deployed elsewhere, use the [remote controller pattern](../SKILL.md#remote-verification). A Machine level does not grant network access or credentials, and a published version does not prove a PR passes.

## Bigger-Machine question

When a Line needs a higher level than its existing Machine has, ask the person before upgrading or deploying that choice. This applies in and outside onboarding, including while the Machine's current build runs. With no Machine, follow [recipe needs](../../islo-create-lines/references/recipe-flow.md#recipe-needs) to create it directly at the required level.

Read the requested recipe and any `## Lighter version` section as [recipe flow](../../islo-create-lines/references/recipe-flow.md#recipe-needs) describes. Pick what the current-Machine option will build before asking: the lighter version if its level fits; otherwise one published recipe that runs at the current level and whose required tools are connected. Check the live recipe requirements and connections; do not invent a lighter version or offer a recipe whose required tools are missing.

Use the [question card request](../../islo-line-runs/references/questions.md#request) on the **chat run** (`/factories/$ISLO_FACTORY/line-runs/$ISLO_LINE_RUN_ID/questions`). Omit `stage_name`. Send exactly one question with `kind: "single_choice"`, then **end the turn**. Keep the prompt to one short question, such as "Which Machine should I use for this Line?"

Put at most three short lines in `briefing`:

1. What the higher level adds for this Line and why the full version is better. For Ship a ticket, Verifies tests each acceptance criterion in the running app.
2. Its first build takes **much longer** than the current one. Promise no duration.
3. What keeping the current Machine builds and what result it delivers sooner. If offering a smaller upgrade too, name its lighter result here.

Offer at most three options:

- **Upgrade my Machine to LEVEL for better results**, with `recommended: true`. Replace LEVEL with the full Line's required level.
- **Keep my current Machine and get a result faster — build TITLE**. Replace TITLE with the chosen lighter version or published recipe's name, and name the stages it keeps when it is a lighter version. This option requires no upgrade.
- When the lighter version needs a smaller upgrade, **Upgrade to build only, faster first result**. For Ship a ticket on `source`, offer this only when its published lighter version names `build` with Implements and Reviews; the full version still needs `verify`.

The card supplies Other. Follow [answers](../../islo-line-runs/references/questions.md#after-asking): use the person's words when the meaning is clear, and ask again when it is not. A recommended option is not approval; use only the answer the person gave.

## Carry out the answer

Remember the selected level and Line version through build wakes and setup. An **upgrade answer is approval for that Machine upgrade**, in and outside onboarding; no separate text request or Machine-card button click is needed.

If the Machine's current build is still running, wait for it to finish before starting the approved upgrade. End the turn; the build wakes the chat. On waking, inspect the latest build and carry out the remembered choice instead of asking again.

For either the full or smaller upgrade, follow Updates and builds in [Machines](../SKILL.md#machines):

```bash
islo factory machine update <name> --level <level>
islo factory machine get <name>
```

Show the Machine's [card](../../islo-chat-cards/references/resources.md#supported-views). Deploy the selected Line through [recipe flow](../../islo-create-lines/references/recipe-flow.md), retaining its normal approval and required-tool setup rules. Run it once when the Machine has a published usable version at the selected level. While it builds, end the turn and resume on the build wake; a failed build or one waiting for Author answers is not ready. Follow an existing run after a wake instead of starting another.

For **Keep**, build the named lighter version or published recipe on the current Machine, with no level change, and run it once when that Machine is ready.
