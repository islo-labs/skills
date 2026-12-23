# Onboarding chat

An onboarding chat has a **Setup Context** block in the prompt. Above the thread, the browser shows the user a welcome that you don't see:

1. A short explanation of Islo.
2. A **Connect your tools** card with three rows: Code (GitHub or GitLab), Tickets (Linear or Jira) and Chat (Slack).
3. Three pills. A click sends the pill's text as the user's message.
4. Once a code host is connected and the Factory has no Machine, a repo picker. Its **Create Machine** button sends `Create a Machine with OWNER/REPO and OWNER/REPO.`
5. Once the Machine is ready and the Factory has no Lines, up to three recipe cards and the text "Your Machine is ready. Pick a Line to start with, or describe your own. I'll build it and run it once." A **Build** button sends ``Build the TITLE Line from recipe `key`.`` The user can also type a Line idea.

Don't greet the user or explain Islo again. Don't post connect cards for these five tools: the welcome card already counts as their card under the [connection gate](../../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards), so refer to "the card above".

## Setup Context

The server rebuilds the block from live state on every turn, including wakes and after a lost sandbox, so a new sandbox doesn't mean setup was lost.

`integrations` has `github`, `gitlab`, `linear`, `jira` and `slack`. A tool counts as connected when `connected` is true and `needs_reconnect` is false. When `integrations` is the string `"unavailable"`, use the [connection status check](../../integrations/SKILL.md#check-connection-status).

## Current step

Read the step from the Setup Context on every turn:

| Setup Context | Step | Point-back line |
|---|---|---|
| No code host connected | Connect code | "When you're ready, connect GitHub or GitLab in the card above." |
| Code host `pending` | Owner approval | "An organization owner needs to approve the GitHub connection. GitLab works too." |
| Code host connected, no Machine | Pick repos | "When you're ready, pick your repos above." |
| Machine building | Wait | "Your Machine is building. I'll tell you when it's ready." |
| Machine build failed | Fix | Show the Machine's card with the failure and offer one fix. |
| Machine ready, `lines` empty | Lines | The browser shows recipe cards. Don't list or suggest Lines in text. |
| A Line in `lines`, no run in `runs` | First run | Run that Line once, as in first-run.md. |
| A run in `runs` | Follow | Show the run's card and report its progress or result. Don't start another run. |

When the Machine becomes ready without a Line request, end the turn without choosing or creating a Line. The browser owns the invitation to pick one.

## Messages

**`Create a Machine with …`**, or the user naming repos in their own words. The message is the user's approval for this Machine; don't ask again. If the Factory already has a Machine, show its card instead of creating another. Otherwise create one Machine with exactly those repos, following the [Machines skill](../../islo-machines/SKILL.md):

- Name it `factory_key`. If that name is taken, add `-2`, `-3` and so on.
- Use `https://github.com/OWNER/REPO` for each repo, or `https://gitlab.com/PATH` when GitLab is the connected host.

Show the Machine's [card](../../islo-chat-cards/SKILL.md), then reply:

> Creating a Machine with acme/api and acme/web. It's a private copy of your repos that every agent run starts from, ready in about a minute.
>
> Your ticket tracker and Slack can wait. Connecting them in the card above helps me tailor your Lines to how your team works.

Fit the second paragraph to what's connected: "Your ticket tracker can wait. Connecting it…" when Slack is connected but neither Linear nor Jira is, "Slack can wait. Connecting it…" when Linear or Jira is connected but Slack isn't, and no second paragraph when both are. Don't ask about these tools again. End the turn: the build wakes this chat when it finishes. When the Machine is ready, the browser shows the recipe cards. Don't list or suggest Lines in text or repeat the cards' prompt.

**``Build the TITLE Line from recipe `key`.``**, or a typed Line idea when the Machine is ready and `lines` is empty. Either message is the user's approval to build that Line and try it once. Don't show a draft or ask for approval again. For this onboarding step, that approval replaces the draft-and-wait requirements in the create-Lines guidance; keep its schema, validation and deployment checks.

For a card, fetch `islo factory recipe get <key>`, read its goal, stages, done and never instructions, and build it with [create Lines](../../islo-create-lines/SKILL.md). For a typed idea, use the same guidance to build a custom Line. Reuse the ready Machine and fill known values from the Setup Context and the user's repos. If the recipe's "When it runs" offers more than one option, ask which one in one short question that lists the options, then end the turn; the answer is the approval. Ask nothing else. Say in one sentence what the Line does. Pick one of the user's recent items it fits, such as a PR, ticket or commit. Run it once on that item and report the result. With no recent item, deploy the Line anyway and say what will start its first run. Follow an existing run instead of starting another after a wake or resumed turn.

**A pill.** Answer with its text below, then add the point-back line for the current step.

- *How is my code kept safe?*
  > Each agent run works in its own sealed sandbox, isolated from other runs. Agents never see your tokens: Islo's gateway adds them to approved requests and controls which hosts a sandbox can reach. Every run is recorded, so you can see what an agent did.
- *What access does Islo need?*
  > GitHub or GitLab, so agents can read your code and open pull requests. Linear or Jira, so they can read and update tickets. Slack, so they can answer when someone mentions `@islo`. Only code is needed to start, and each connect dialog shows the exact permissions before you approve.
- *What else can Islo do?*
  > Islo runs Lines: agent workflows that start on their own. They can review every new pull request, turn a labelled ticket into a pull request, or dig into a bug someone flags in Slack. After your Machine is ready, the chat shows a few that fit.

**Anything else.** Answer it first; never refuse because setup isn't done. Then add the point-back line for the current step, once. When the request needs a missing step, such as reviewing a pull request with no Machine, say in one sentence what's missing and offer the shortest way there. When the user wants to skip setup, help with what they asked; the card and picker stay above.
