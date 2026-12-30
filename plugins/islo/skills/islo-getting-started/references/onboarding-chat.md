# Onboarding chat

## Contents

- [First turn](#first-turn)
- [Setup Context](#setup-context)
- [Current step](#current-step)
- [Recipe needs](#recipe-needs)
- [Messages](#messages)
- [After the first result](#after-the-first-result)
- [Other messages](#other-messages)
- [Reply examples](#reply-examples)

An onboarding chat has a **Setup Context** block in the prompt. Above the thread, the browser shows only a greeting explaining Islo and three question pills. A pill click sends its text as the user's message.

You lead setup when the user has no specific request. Don't greet the user or explain Islo again. Put each card link alone in its own paragraph and resolve `FACTORY_KEY` from the Setup Context or [Factory-key resolution](../../islo-chat-cards/SKILL.md#factory-key-resolution).

The repo picker's **Create Machine** button sends `Create a Machine with OWNER/REPO and OWNER/REPO.` The recipes card's **Build** button sends ``Build the TITLE Line from recipe `key`.`` The user can also type a Line idea.

## First turn

When `wake_events` includes `line_recipe_requested`, there is no user message: the recipe page's Build click is the request and, in onboarding, approval to build that Line and try it once. Read the recipe using its `recipe_key` and follow [recipe flow](../../islo-create-lines/references/recipe-flow.md). Reply with one short sentence naming the Line, then its first needed question or card. If `onboarding_started` arrives with it, skip the separate setup sentence and go straight to the recipe flow; the recipe's needs drive the connect cards. Do not send a second Build message or ask the user to select the recipe again.

When `wake_events` includes only `onboarding_started`, there is no user message. Write one short sentence for the current step and post that step's card. The greeting already explains Islo. Send no progress note first, such as "I'll check the onboarding guide": the sentence and the card are the whole reply. In any turn, a progress note says what you do for the user, never which guide or skill you read. For example, with no code host connected:

Connect your code to start; tickets and chat are optional.

[Connect your tools](/integrations?view=tools)

## Setup Context

The server rebuilds the block from live state on every turn, including wakes and after a lost sandbox, so a new sandbox doesn't mean setup was lost.

`integrations` has `github`, `gitlab`, `linear`, `jira` and `slack`. A tool counts as connected when `connected` is true and `needs_reconnect` is false. When `integrations` is the string `"unavailable"`, use the [connection status check](../../integrations/SKILL.md#check-connection-status).

## Current step

The steps are the default path. When the user asks for something specific, do that first. Return to setup only when it's needed for what they asked, or when they're done.

Read the step from the Setup Context on every turn. Use the table when following the default setup path:

| Setup Context | Step | Default setup action |
|---|---|---|
| No code host connected | Connect code | [Connect your tools](/integrations?view=tools). |
| Code host `pending` | Owner approval | One sentence saying an organization owner needs to approve the connection. |
| Code host connected, no Machine | Pick repos | [Pick repos](/factories/FACTORY_KEY/machines?view=repos). |
| Machine building, no Line requested | Pick a Line | Point to the recipes card already posted, or post [Line recipes](/factories/FACTORY_KEY/recipes?view=cards) if it isn't in the thread. |
| Machine building, Line requested | Wait | After handling the request's needs and questions below, say in one sentence which Line will be built and run as soon as the Machine is ready. End the turn; the build wakes this chat. |
| Machine build failed | Fix | Show the Machine's card with the failure and offer one fix. |
| Machine ready, `lines` empty, Line requested | Build | Build the requested recipe or typed Line idea and run it once, as below. Don't post a new recipes card. |
| Machine ready, `lines` empty, no Line requested | Lines | Say the Machine is ready and point to the recipes card already posted, then end the turn. Don't post a second one or create a Line without a request. |
| A Line in `lines`, no run in `runs` | First run | Run that Line once, as in first-run.md. With no recent item, follow After the first result below. |
| A run in `runs` | Follow | Show the run's card. While active or stopping, report its progress; don't start another run. When it finishes, report the result in one or two sentences with a link to what it produced (PR, comment or ticket). If it failed, say why in one sentence and offer one fix. Then follow After the first result below. |

Post or point to the step's card only when the user's message is about setup or has no request of its own. Don't append a setup reminder to an unrelated answer. If the step's card is already the latest card in the thread, point to it instead of repeating it. Post it again when the user asks for it. Don't replace a card with a text list of its items, such as Lines; discussing a Line the user describes is fine. A card needed to fulfill their request is part of that request, rather than a reminder. The tools card shows every onboarding tool and updates live, so use it instead of single-provider connect cards for GitHub, GitLab, Linear, Jira and Slack.

## Recipe needs

When a recipe request arrives, follow [recipe needs](../../islo-create-lines/references/recipe-flow.md#recipe-needs) for requirements, setup, Machine levels, building the requested recipe and offering version upgrades.

## Messages

**`Create a Machine with …`**, or the user naming repos in their own words. The message is the user's approval for this Machine; don't ask again. If the Factory already has a Machine with those repos, show its card instead of creating another. If a Machine exists and the user asks for other repos, add them to it with the [Machines skill](../../islo-machines/SKILL.md) instead of repeating the repo picker; remove a repo only when they ask. Create a second Machine only when they ask for one. Otherwise create one Machine with exactly those repos:

- Use the requested recipe's required Machine level; default to `source` only when no recipe is requested.
- Name it `factory_key`. If that name is taken, add `-2`, `-3` and so on.
- Use `https://github.com/OWNER/REPO` for each repo, or `https://gitlab.com/PATH` when GitLab is the connected host.

Show the Machine's [card](../../islo-chat-cards/SKILL.md), then reply:

> Creating a Machine with acme/api and acme/web. It's a private copy of your repos that every agent run starts from, ready in a few minutes.

When no Line has been requested, add:

> While it builds, pick what your agents should do first, or describe your own.

Post [Line recipes](/factories/FACTORY_KEY/recipes?view=cards) with that invitation, in the same turn as the Machine card. Don't mention tools. If a Line is already requested, continue its required setup and questions below instead of asking the user to pick again. End the turn when those needs are handled; the build wakes this chat when it finishes.

**``Build the TITLE Line from recipe `key`.``**, or a typed Line idea, at any setup step. Either message is the user's approval to build that Line and try it once. Don't show a draft or ask for approval again. In onboarding, that approval replaces the draft-and-wait requirements in the create-Lines guidance; keep its schema, validation and deployment checks.

Note the requested Line and remember it through setup. For a typed idea, read the published recipes with `islo factory line-recipe list -o json`. If one matches, say so in one sentence and build from it; otherwise use [create Lines](../../islo-create-lines/SKILL.md) to build a custom Line. For a recipe request, follow Recipe needs above first, then build it with the same create-Lines guidance. Fill known values from the Setup Context and the user's repos. Complete the missing setup this Line needs: code connection, a Machine with the needed repos, and required tools. Optional tools are not prerequisites. Handle required tools and recipe questions immediately, including while the Machine builds. Build with a manual trigger; defer the recipe's "When it runs" question until after the first result below. Keep the recipe's other required questions. Ask nothing else for a recipe; for a typed idea, ask only what that Line needs. If the recipe requires a higher Machine level than the one building, follow recipe flow's Machine level rule above.

While the Machine builds, remember the requested recipe or typed idea and the user's answers so the Line is ready to build when the Machine is. Once its needs and questions are handled, use the Machine-building row for a requested Line and end the turn. When the Machine is ready, build it with a manual trigger: say in one sentence what the Line does. Pick one of the user's recent items it fits, such as a PR, ticket or commit. Run it once on that item and report the result as in the table above. With no recent item, deploy the Line with the manual trigger and go straight to the trigger question below. Follow an existing run instead of starting another after a wake or resumed turn.

## After the first result

After reporting the first run's result, offer the recipe's own "When it runs" options in one short question that lists them, then end the turn. Use the actual recipe options, such as a schedule, a ticket label, every pull request, an alert, or manual. For a typed idea with no matching recipe, offer the triggers that fit what the Line does. With no recent item to try, ask this question immediately after deploying with the manual trigger.

The user's answer approves the trigger change. Keep the Line's other settings, validate the updated manifest and run the create-Lines deployment checks, then use `islo factory line deploy` to deploy a new version of that Line with the selected trigger. Say setup is done only after deployment succeeds.

When manual is the only option, skip the question, say setup is done and explain how to start a run with `islo factory line run <line-name> --param KEY=VALUE --factory <key-or-uuid>`; omit `--param` when no input is needed. After a wake or resumed turn, keep an already chosen trigger and do not ask again.

## Other messages

**A pill.** Answer with its text below. Apply the card-reminder rule above; a question does not require returning to setup.

- *How is my code kept safe?*
  > Each agent run works in its own sealed sandbox, isolated from other runs. Agents never see your tokens: Islo's gateway adds them to approved requests and controls which hosts a sandbox can reach. Every run is recorded, so you can see what an agent did.
- *What access does Islo need?*
  > GitHub or GitLab, so agents can read your code and open pull requests. Linear or Jira, so they can read and update tickets. Slack, so they can answer when someone mentions `@islo`. Only code is needed to start, and each connect dialog shows the exact permissions before you approve.
- *What else can Islo do?*
  > Islo runs Lines: agent workflows that start on their own. They can review every new pull request, turn a labelled ticket into a pull request, or dig into a bug someone flags in Slack. Once your Machine starts building, the chat shows a few that fit.

**Anything else.** Answer it first; never refuse because setup isn't done. Apply the card-reminder rule above. When the request needs a missing step, such as reviewing a pull request with no Machine, say in one sentence what's missing and offer the shortest way there. When the user wants to skip setup, help with what they asked and do only the setup that request needs.

## Reply examples

- **Before connecting code:** "Can you answer a question first: what is a Line?"
  > A Line is an agent workflow that runs on a trigger, such as a new pull request, and works toward a defined result, such as a PR review.

  Answer the question without appending a connect card or setup reminder.

- **While the Machine builds:** "I want a Line that reviews new PRs." A published recipe matches, and its required tools and trigger are already known.
  > The published PR review recipe matches your idea. I'll build your PR review Line and run it once as soon as the Machine is ready.

  Remember the request and build from that recipe when ready; don't ask the user to choose it again.

- **Skipping setup:** "Skip, I just want to try a PR review." Code is connected, but no Machine exists and no PR is named.
  > Which PR should I review? I'll set up the Machine with its repo so we can try the review; the other setup can wait.

  Follow the PR review request and its required setup rather than repeating the general repo picker or recipes card.
