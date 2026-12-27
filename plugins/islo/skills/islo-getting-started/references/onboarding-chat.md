# Onboarding chat

An onboarding chat has a **Setup Context** block in the prompt. Above the thread, the browser shows only a greeting explaining Islo and three question pills. A pill click sends its text as the user's message.

You lead setup: read the current step and post its card in your reply. Don't greet the user or explain Islo again. Put each card link alone in its own paragraph and resolve `FACTORY_KEY` from the Setup Context or [Factory-key resolution](../../islo-chat-cards/SKILL.md#factory-key-resolution).

The repo picker's **Create Machine** button sends `Create a Machine with OWNER/REPO and OWNER/REPO.` The recipes card's **Build** button sends ``Build the TITLE Line from recipe `key`.`` The user can also type a Line idea.

## First turn

When `wake_events` includes `onboarding_started`, there is no user message. Write one short sentence for the current step and post that step's card. The greeting already explains Islo. Send no progress note first, such as "I'll check the onboarding guide": the sentence and the card are the whole reply. In any turn, a progress note says what you do for the user, never which guide or skill you read. For example, with no code host connected:

Connect your code to start; tickets and chat are optional.

[Connect your tools](/integrations?view=tools)

## Setup Context

The server rebuilds the block from live state on every turn, including wakes and after a lost sandbox, so a new sandbox doesn't mean setup was lost.

`integrations` has `github`, `gitlab`, `linear`, `jira` and `slack`. A tool counts as connected when `connected` is true and `needs_reconnect` is false. When `integrations` is the string `"unavailable"`, use the [connection status check](../../integrations/SKILL.md#check-connection-status).

## Current step

Read the step from the Setup Context on every turn:

| Setup Context | Step | What to post |
|---|---|---|
| No code host connected | Connect code | [Connect your tools](/integrations?view=tools). |
| Code host `pending` | Owner approval | One sentence saying an organization owner needs to approve the connection. |
| Code host connected, no Machine | Pick repos | [Pick repos](/factories/FACTORY_KEY/machines?view=repos). |
| Machine building | Wait | The Machine's card, with "Your Machine is building. I'll tell you when it's ready." |
| Machine build failed | Fix | Show the Machine's card with the failure and offer one fix. |
| Machine ready, `lines` empty, no requested recipe | Lines | One sentence inviting the user to pick a Line or describe their own, then [Line recipes](/factories/FACTORY_KEY/recipes?view=cards). Don't list or suggest Lines in text. |
| A Line in `lines`, no run in `runs` | First run | Run that Line once, as in first-run.md. |
| A run in `runs` | Follow | Show the run's card and report its progress or result. Don't start another run. |

Post the tools, repo picker or recipes card again when the user asks for it or returns to that step. Otherwise, post the step's card, or point to the one you already posted. The tools card shows every onboarding tool and updates live, so use it instead of single-provider connect cards for GitHub, GitLab, Linear, Jira and Slack.

When the Machine becomes ready without a Line request, post one invitation sentence and the recipes card, then end the turn without choosing or creating a Line.

## Recipe needs

When a recipe request arrives, run `islo factory line-recipe get <key>` first and read its `requirements`, as well as its goal, stages, done and never instructions. Remember the requested recipe while setup continues; the request is approval to build it and try it once in onboarding.

Before setup is done, explain the order in one sentence, for example: "First we'll connect your code and set up a Machine, then I'll build Review PRs." Continue through the setup cards. As soon as the required setup and Machine are ready, build the requested recipe without posting the recipes card or asking the user to select it again.

- **Required tools:** Treat every required tool as a setup step for this request, even when onboarding normally makes it optional. At the tools step, explain that this Line needs it and wait until the live tools card shows it connected (not pending or needing reconnect). Optional tools stay optional. Outside onboarding, post the provider's connect card, such as `/integrations?connect=linear&view=connect`. For required MCP servers, post the MCP setup card from [setup and connect](../../islo-chat-cards/references/setup-and-connect.md) and wait for a live connection.
- **Machine level:** Create a new Machine directly at the recipe's required `machine` level, including `build` or `verify`, rather than creating at `source` then upgrading. Explain that this takes longer and may ask questions. For an existing lower-level Machine, post its card with `&level=<level>` and let the user click "Build at LEVEL level"; do not start the upgrade yourself. Deploy the Line anyway and explain that its runs need the upgrade.
- **Recipes with versions:** For recipes published at `source` with additional stages on a higher Machine, such as Ship a ticket and Docs sync, build the version that fits the current Machine. After its first run, offer an upgrade once in one sentence, explaining what the additional stages add.

Explain each gap in one sentence. Ask about nothing else.

## Messages

**`Create a Machine with …`**, or the user naming repos in their own words. The message is the user's approval for this Machine; don't ask again. If the Factory already has a Machine, show its card instead of creating another. Otherwise create one Machine with exactly those repos, following the [Machines skill](../../islo-machines/SKILL.md):

- Use the requested recipe's required Machine level; default to `source` only when no recipe is requested.
- Name it `factory_key`. If that name is taken, add `-2`, `-3` and so on.
- Use `https://github.com/OWNER/REPO` for each repo, or `https://gitlab.com/PATH` when GitLab is the connected host.

Show the Machine's [card](../../islo-chat-cards/SKILL.md), then reply:

> Creating a Machine with acme/api and acme/web. It's a private copy of your repos that every agent run starts from, ready in about a minute.
>
> Your ticket tracker and Slack can wait. Connecting them helps me tailor your Lines to how your team works.

Only describe tools as optional when the requested recipe does not require them. Fit the second paragraph to what's connected: "Your ticket tracker can wait. Connecting it…" when Slack is connected but neither Linear nor Jira is, "Slack can wait. Connecting it…" when Linear or Jira is connected but Slack isn't, and no second paragraph when both are. Point to the tools card you already posted. Don't ask about these tools again. End the turn: the build wakes this chat when it finishes. When the Machine is ready, build a pending recipe request immediately; otherwise post one invitation sentence and the recipes card. Don't list or suggest Lines in text.

**``Build the TITLE Line from recipe `key`.``**, at any setup step, or a typed Line idea when the Machine is ready and `lines` is empty. Either message is the user's approval to build that Line and try it once. Don't show a draft or ask for approval again. For this onboarding step, that approval replaces the draft-and-wait requirements in the create-Lines guidance; keep its schema, validation and deployment checks.

For a recipe request, follow Recipe needs above first, then build it with [create Lines](../../islo-create-lines/SKILL.md). For a typed idea, use the same guidance to build a custom Line. Reuse the ready Machine and fill known values from the Setup Context and the user's repos. If the recipe's "When it runs" offers more than one option, ask which one in one short question that lists the options, then end the turn; the answer is the approval. Ask nothing else. Say in one sentence what the Line does. Pick one of the user's recent items it fits, such as a PR, ticket or commit. Run it once on that item and report the result. With no recent item, deploy the Line anyway and say what will start its first run. Follow an existing run instead of starting another after a wake or resumed turn.

**A pill.** Answer with its text below, then post the current step's card, or point to the one you already posted.

- *How is my code kept safe?*
  > Each agent run works in its own sealed sandbox, isolated from other runs. Agents never see your tokens: Islo's gateway adds them to approved requests and controls which hosts a sandbox can reach. Every run is recorded, so you can see what an agent did.
- *What access does Islo need?*
  > GitHub or GitLab, so agents can read your code and open pull requests. Linear or Jira, so they can read and update tickets. Slack, so they can answer when someone mentions `@islo`. Only code is needed to start, and each connect dialog shows the exact permissions before you approve.
- *What else can Islo do?*
  > Islo runs Lines: agent workflows that start on their own. They can review every new pull request, turn a labelled ticket into a pull request, or dig into a bug someone flags in Slack. After your Machine is ready, the chat shows a few that fit.

**Anything else.** Answer it first; never refuse because setup isn't done. Then post the current step's card, or point to the one you already posted, once. When the request needs a missing step, such as reviewing a pull request with no Machine, say in one sentence what's missing and offer the shortest way there. When the user wants to skip setup, help with what they asked.
