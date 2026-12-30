# Recipe flow

Build a Line from a recipe: a recipe page's Build click, the in-chat recipe card, or a recipe chosen during onboarding.

## Start a recipe build

When `wake_events` includes `line_recipe_requested`, there is no user message: the recipe page's Build click is the request. Run `islo factory line-recipe get <recipe_key>` using that event's `recipe_key`, then reply with one short sentence naming the Line, followed by the first question or card its needs require. Check its [recipe needs](#recipe-needs) and use the returned goal, stages, done and never instructions. In onboarding (the prompt has a Setup Context block), the click approves building this Line and trying it once, so skip the draft. Outside onboarding, keep the [approval boundary](../SKILL.md#approval-before-effects) before creating resources or running a Line.

When both `onboarding_started` and `line_recipe_requested` arrive in one turn, skip the separate setup sentence and enter this recipe flow directly; its requirements determine the setup and connect cards. Remember the recipe through setup.

Keep handling the in-chat recipe card's legacy text. For ``Build the TITLE Line from recipe `key`.``, run `islo factory line-recipe get <key>` first, check its [recipe needs](#recipe-needs), and build from its goal, stages, done and never instructions. In an onboarding chat (the prompt has a Setup Context block), follow [onboarding-chat.md](../../islo-getting-started/references/onboarding-chat.md): there the Build click is the approval, so skip the draft.

Then continue with the [create Lines workflow](../SKILL.md#workflow).

## Recipe needs

Read the recipe's `requirements` along with its instructions. Remember the requested recipe while setup continues; in onboarding, the request is approval to build it and try it once.

Before setup is done, explain the order in one sentence, for example: "First we'll connect your code and set up a Machine, then I'll build Review PRs." Continue through the setup cards. As soon as the required setup and Machine are ready, build the requested recipe without posting the recipes card or asking the user to select it again.

- **Required tools:** Treat every required tool as a setup step for this request, even when onboarding normally makes it optional. At the tools step, explain that this Line needs it and wait until the live tools card shows it connected (not pending or needing reconnect). Optional tools stay optional. Outside onboarding, post the provider's connect card, such as `/integrations?connect=linear&view=connect`. For required MCP servers, post the MCP setup card from [setup and connect](../../islo-chat-cards/references/setup-and-connect.md) and wait for a live connection.
- **Machine level:** Create a new Machine directly at the recipe's required `machine` level, including `build` or `verify`, rather than creating at `source` then upgrading. Explain that this takes longer and may ask questions. For an existing lower-level Machine, follow the [bigger-Machine question](../../islo-machines/references/levels.md#bigger-machine-question) before upgrading or deploying; continue with the user's chosen level and Line.
- **Lighter versions:** A recipe body may have a `## Lighter version` section naming a lower Machine level and the stages it keeps. Read that section rather than inferring a version from the recipe's title or published requirement. Offer it in the bigger-Machine question: as Keep when it fits the current Machine, or as the third option when it needs a smaller upgrade. Explain in the briefing why the full version is better and that the lighter version delivers a result sooner. Build the chosen version using its named level and retained stages; keep the full recipe's published `machine` requirement unchanged. When no lighter version fits the current Machine, name one published recipe that does and has its required tools connected for the Keep option.

Explain each gap in one sentence. Ask about nothing else.
