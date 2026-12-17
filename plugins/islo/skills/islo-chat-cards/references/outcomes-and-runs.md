# Outcomes and runs

## Run questions

An accepted answer clears the stored question from the card. A cancelled run's question is read-only, with a cancellation notice and no send action. A run with no open question displays that state.

## List filters

List cards default to 5 items. Add `limit=1` through `limit=10` to choose a smaller or larger list. Values outside that range are clamped. Show all opens the destination page with the same filters and removes `view` and `limit`.

| List | Filters |
|---|---|
| Runs | `status` and `name` accept comma-separated values; `q`, `waiting_for_answer=true`, and `mine=true` also work |
| Lines | `q` and `trigger` |
| Knowledge | `q`, `level`, and `tag` |

For example, show up to three matching runs awaiting answers:

```markdown
[Release runs awaiting answers](/factories/FACTORY_KEY/runs?view=inbox&name=release&q=approval&waiting_for_answer=true&limit=3)
```

To ask a new question, follow the permission and request-body rules in [questions.md](../../islo-line-runs/references/questions.md). A `view=question` link only displays a question already stored on the referenced run.


## Creation outcomes

After successfully creating or deploying an item, post exactly one card link for it, alone in its own paragraph. Use the returned name or ID and follow [Factory-key resolution](../SKILL.md#factory-key-resolution).

```markdown
[linear-standup](/factories/FACTORY_KEY/lines/linear-standup?view=card)
```

Use the same rule for Agents (`/factories/FACTORY_KEY/agents/AGENT_NAME?view=card`), Machines (`/factories/FACTORY_KEY/machines/MACHINE_NAME?view=card`), explicitly requested standalone Jobs (`/factories/FACTORY_KEY/jobs/JOB_NAME?view=card`), and Knowledge items (`/factories/FACTORY_KEY/knowledge/SLUG?view=card`). Environments belong to the tenant: use their returned ID at `/settings/environments/ENVIRONMENT_ID?view=card`, with no Factory prefix. Do not post a success card when creation failed, repeat the same card in a list or sentence, or add follow-up suggestion chips.

Run it now opens the existing run dialog so the user can choose version, region, and inputs. A Line without an active version cannot run. Starting a Line from its card keeps the conversation open and shows run progress with Open run.
