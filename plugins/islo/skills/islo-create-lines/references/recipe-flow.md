# Recipe flow

Offer recipes, then build a Line from one: a recipe page's Build click, the in-chat recipe card, or a recipe chosen during onboarding.

## Offer recipes

When the user asks what Lines they could add:

- **No goal named:** in Agent chat, post [Line recipes](/factories/FACTORY_KEY/recipes?view=cards) alone in its own paragraph instead of listing recipes; the card shows every recipe, the ones that fit first. Elsewhere ([where you are running](../../platform/SKILL.md#where-you-are-running)), list two or three that fit in text.
- **A goal named:** read `islo factory line-recipe list -o json` and offer one or two that fit the goal.

A recipe fits when its required tools, MCP slots, webhooks and published Machine level are met; optional tools are not prerequisites. In onboarding, post the card when [onboarding chat](../../islo-getting-started/references/onboarding-chat.md) says.

## Start a recipe build

When `wake_events` includes `line_recipe_requested`, the Build click is the request. The event may arrive alongside the recipe card's readable user message (`Build the TITLE Line.`) or alone from the recipe page. Handle both the same; use the event's `recipe_key` rather than parsing the message. Run `islo factory line-recipe get <recipe_key>` using that event's `recipe_key`, then reply with one short sentence naming the Line, followed by the first question or card its needs require. Check its [recipe needs](#recipe-needs) and use the returned goal, stages, done and never instructions. In onboarding (the prompt has a Setup Context block), the click approves building this Line and trying it once, so skip the draft. Outside onboarding, keep the [approval boundary](../SKILL.md#approval-before-effects) before creating resources or running a Line.

When both `onboarding_started` and `line_recipe_requested` arrive in one turn, skip the separate setup sentence and enter this recipe flow directly; its requirements determine the setup and connect cards. Remember the recipe through setup. A later “I connected X.” message continues that build; recheck the live connection and continue its next unmet need, rather than starting a new topic.

Then continue with the [create Lines workflow](../SKILL.md#workflow).

## Recipe needs

Read the recipe's `requirements` along with its instructions. Remember the requested recipe while setup continues; in onboarding, the request is approval to build it and try it once.

Before setup is done, explain the order in one sentence, for example: "First we'll connect your code and set up a Machine, then I'll build Review PRs." Continue through the setup cards. As soon as the required setup and Machine are ready, build the requested recipe without posting the recipes card or asking the user to select it again.

- **Required tools:** Treat every required tool as a setup step for this request, even when onboarding normally makes it optional. At the tools step, explain that this Line needs it and wait until the live tools card shows it connected (not pending or needing reconnect). Optional tools stay optional. For a requested recipe, post the missing provider's connect card, such as `/integrations?connect=slack&view=connect`, including in onboarding. When a slot allows more than one provider, use the selected repo or existing connection to choose; ask only when the choice is unknown. For required MCP servers, post the MCP setup card from [setup and connect](../../islo-chat-cards/references/setup-and-connect.md) and wait for a live connection.
- **Machine level:** Create a new Machine directly at the recipe's required `machine` level, including `build` or `verify`, rather than creating at `source` then upgrading. Explain that this takes longer and may ask questions. For an existing lower-level Machine, follow the [bigger-Machine question](../../islo-machines/references/levels.md#bigger-machine-question) before upgrading or deploying; continue with the user's chosen level and Line.
- **Webhook:** Ask which tool sends the events. Say plainly that the tool still has to send to the Line, and don't call the Line live until one real delivery has started a run.
- **Lighter versions:** A recipe body may have a `## Lighter version` section naming a lower Machine level and the stages it keeps. Read that section rather than inferring a version from the recipe's title or published requirement. Offer it in the bigger-Machine question: as Keep when it fits the current Machine, or as the third option when it needs a smaller upgrade. Explain in the briefing why the full version is better and that the lighter version delivers a result sooner. Build the chosen version using its named level and retained stages; keep the full recipe's published `machine` requirement unchanged. When no lighter version fits the current Machine, name one published recipe that does and has its required tools connected for the Keep option.

Explain each gap in one sentence. Ask about nothing else.

## Fill the Line from known facts

- Fill values already available from Setup Context, the selected repos, inventory and the user's answers. For a team name, use the GitHub organization name when known; don't ask for it again. Ask only for a value with no known or sensible default, such as the Slack destination channel.
- Send all genuine questions for the turn in one [question-card request](../../islo-line-runs/references/questions.md), rather than posting one card per question.
- Every stage that touches a repo names that repo's host, URL and command-line tool in its prompt: GitHub with `gh`, or GitLab with `glab`. Take these from the repo the user picked, even when both hosts are connected; do not make a downstream agent guess from `{{repository}}` alone.

## Try it, then choose when it runs

Every recipe build, in onboarding or not, shows the user a result before they choose what starts the Line.

1. Deploy the Line with a `manual` trigger. In this first version, give every input needed by the recipe's “When it runs” options a meaningful default, using the known repo, team and scope. Check the scheduled and other offered trigger paths before deploying so they can run without manual-only required inputs. Choosing a schedule later changes the trigger, without a second deploy to repair missing input defaults. Outside onboarding, the draft shows `manual` and says you'll ask when it should run after the first result; its approval covers the deploy and one test run.
2. Run it once on one of the user's recent items it fits, such as a PR, ticket or commit, as in [first run](../../islo-getting-started/references/first-run.md). Report the result in one or two sentences with a link to what it produced. If the first run failed because of how you built the Line, fix your own Line, validate, redeploy and run once more without asking permission. The original approval covers this behavior-preserving repair and one retry. Ask only if the fix changes what the Line does. Keep the requested behavior and scope. Inspect the first failure before retrying and report the retry's actual result; do not loop beyond that one repair run. With no fitting item, skip the run. If the build cannot finish, the failure cannot be repaired without changing behavior, or the repaired run still fails, report why in one sentence and, in Agent chat, post [Line recipes](/factories/FACTORY_KEY/recipes?view=cards) again so the user can choose another recipe. End that turn rather than asking when a failed Line should run.
3. Ask when it should run in one [question card](../../islo-line-runs/references/questions.md) request on the chat (no `stage_name`): a `single_choice` question listing the recipe's "When it runs" options plus "Keep it manual". For a Line built from a typed idea, list the triggers that fit it. The `briefing` says what each option would start. Add the chosen trigger's [scope questions](../SKILL.md#triggers), such as the repository or label, to the same request, then end the turn. When manual is the only option, skip the card and say how to start a run.
4. The answer approves the trigger change. Validate and deploy a new version of the Line with that trigger, then confirm in one sentence. After a wake or resumed turn, keep a trigger already chosen and don't ask again.
