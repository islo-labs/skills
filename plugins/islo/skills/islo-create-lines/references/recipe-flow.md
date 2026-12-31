# Recipe flow

Offer recipes, then build a Line from one: a recipe page's Build click, the in-chat recipe card, or a recipe chosen during onboarding.

## Offer recipes

When the user asks what Lines they could add:

- **No goal named:** in Agent chat, post [Line recipes](/factories/FACTORY_KEY/recipes?view=cards) alone in its own paragraph instead of listing recipes; the card shows every recipe, the ones that fit first. Elsewhere ([where you are running](../../platform/SKILL.md#where-you-are-running)), list two or three that fit in text.
- **A goal named:** read `islo factory line-recipe list -o json` and offer one or two that fit the goal.

A recipe fits when its required tools, MCP slots, webhooks and published Machine level are met; optional tools are not prerequisites. In onboarding, post the card when [onboarding chat](../../islo-getting-started/references/onboarding-chat.md) says.

## Start a recipe build

When `wake_events` includes `line_recipe_requested`, there is no user message: the recipe page's Build click is the request. Run `islo factory line-recipe get <recipe_key>` using that event's `recipe_key`, then reply with one short sentence naming the Line, followed by the first question or card its needs require. Check its [recipe needs](#recipe-needs) and use the returned goal, stages, done and never instructions. In onboarding (the prompt has a Setup Context block), the click approves building this Line and trying it once, so skip the draft. Outside onboarding, keep the [approval boundary](../SKILL.md#approval-before-effects) before creating resources or running a Line.

When both `onboarding_started` and `line_recipe_requested` arrive in one turn, skip the separate setup sentence and enter this recipe flow directly; its requirements determine the setup and connect cards. Remember the recipe through setup.

The recipe card's Build sends ``Build the TITLE Line from recipe `key`.``. For it, run `islo factory line-recipe get <key>` first, check its [recipe needs](#recipe-needs), and build from its goal, stages, done and never instructions. In an onboarding chat (the prompt has a Setup Context block), follow [onboarding-chat.md](../../islo-getting-started/references/onboarding-chat.md): there the Build click is the approval, so skip the draft.

Then continue with the [create Lines workflow](../SKILL.md#workflow).

## Recipe needs

Read the recipe's `requirements` along with its instructions. Remember the requested recipe while setup continues; in onboarding, the request is approval to build it and try it once.

Before setup is done, explain the order in one sentence, for example: "First we'll connect your code and set up a Machine, then I'll build Review PRs." Continue through the setup cards. As soon as the required setup and Machine are ready, build the requested recipe without posting the recipes card or asking the user to select it again.

- **Required tools:** Treat every required tool as a setup step for this request, even when onboarding normally makes it optional. At the tools step, explain that this Line needs it and wait until the live tools card shows it connected (not pending or needing reconnect). Optional tools stay optional. Outside onboarding, post the provider's connect card, such as `/integrations?connect=linear&view=connect`. For required MCP servers, post the MCP setup card from [setup and connect](../../islo-chat-cards/references/setup-and-connect.md) and wait for a live connection.
- **Machine level:** Create a new Machine directly at the recipe's required `machine` level, including `build` or `verify`, rather than creating at `source` then upgrading. Explain that this takes longer and may ask questions. For an existing lower-level Machine, follow the [bigger-Machine question](../../islo-machines/references/levels.md#bigger-machine-question) before upgrading or deploying; continue with the user's chosen level and Line.
- **Webhook:** Ask which tool sends the events, then build the Line with a [webhook trigger](../SKILL.md#triggers). Say plainly that the tool still has to send to it, and don't call the Line live until one real delivery has started a run.
- **Lighter versions:** A recipe body may have a `## Lighter version` section naming a lower Machine level and the stages it keeps. Read that section rather than inferring a version from the recipe's title or published requirement. Offer it in the bigger-Machine question: as Keep when it fits the current Machine, or as the third option when it needs a smaller upgrade. Explain in the briefing why the full version is better and that the lighter version delivers a result sooner. Build the chosen version using its named level and retained stages; keep the full recipe's published `machine` requirement unchanged. When no lighter version fits the current Machine, name one published recipe that does and has its required tools connected for the Keep option.

Explain each gap in one sentence. Ask about nothing else.

## Try it, then choose when it runs

Every recipe build, in onboarding or not, shows the user a result before they choose what starts the Line.

1. Deploy the Line with a `manual` trigger. Outside onboarding, the draft shows `manual` and says you'll ask when it should run after the first result; its approval covers the deploy and one test run.
2. Run it once on one of the user's recent items it fits, such as a PR, ticket or commit, as in [first run](../../islo-getting-started/references/first-run.md). Report the result in one or two sentences with a link to what it produced. If it failed, say why in one sentence and offer one fix. With no fitting item, skip the run.
3. Ask when it should run in one [question card](../../islo-line-runs/references/questions.md) request on the chat (no `stage_name`): a `single_choice` question listing the recipe's "When it runs" options plus "Keep it manual". For a Line built from a typed idea, list the triggers that fit it. The `briefing` says what each option would start. Add the chosen trigger's [scope questions](../SKILL.md#triggers), such as the repository or label, to the same request, then end the turn. When manual is the only option, skip the card and say how to start a run.
4. The answer approves the trigger change. Validate and deploy a new version of the Line with that trigger, then confirm in one sentence. After a wake or resumed turn, keep a trigger already chosen and don't ask again.
