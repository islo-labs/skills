# Run control and debugging

How to inspect, steer, and debug line runs. Verbs here match the current CLI contract.

If you started the run for a chat request, follow [Waiting for line runs you start](../SKILL.md#wait-for-line-runs) before using recovery commands. The controls below do not authorize intervention in a run you are only observing.

## The verbs

```bash
islo factory line-run status <run-id>
islo factory line-run events <run-id>
islo factory line-run stop <run-id> --reason "<why>"
islo factory line-run retry <run-id>
islo factory line-run steer <run-id> <stage> --param KEY=VALUE
islo factory line-run ask <run-id> --message "<question>"
islo factory line-run agent-turn <run-id> --stage-name <stage> --message "<message>"
```

- `stop` interrupts in-flight work and parks the run as `stopped`; `steer` resumes it.
- `retry` reruns the latest failed stage (for a parallel group, every failed member) and continues the line. No flags; the failed stage is implied.
- `steer` sends a stopped or finished run back to a named stage. Steering an active run returns 409; stop first, then steer. `--param` overrides merge over the stage's last attempt params and are type-coerced against the job manifest; unset params are inherited.
- An open question alone does not block `steer` or `retry`. The Manager may interpret the person's exact free-text chat message as their answer and route accordingly. Never invent an answer without user input or dismiss remaining questions merely to route. For question delivery and reply handling, see [questions.md](../SKILL.md#questions).
- A failed stage goes to the Line Manager, which follows the `line-manager-recovery` skill: plain retries until the stage's `max_attempts` (default 3) is reached, then up to two diagnosed recovery attempts, then stop. To opt a stage out, see "Failed stages and opting out of recovery" in [line-manifest.md](../../islo-create-lines/references/line-manifest.md).
- `ask` messages the line manager about the run: reassess, explain, or route.
- `agent-turn` sends another turn to one stage's successful agent session. Use it for the stage's agent; use `ask` for the manager.

## Failure modes to commands

| Symptom | Do this |
|---------|---------|
| Trigger fired but no run appeared | `islo factory line-run list --line <name> --paged --limit 20`, `islo factory triggers list`, then check providers with the [integrations skill](../../integrations/SKILL.md#check-connection-status) |
| Stage failed | `islo factory line-run events <run-id>`, then `islo job event <command-id>` for the failing step's detail |
| Agent did the wrong thing mid-stage | `islo factory line-run agent-turn` with a corrective message; inspect with `islo ssh <sandbox>` and `islo logs <sandbox>` |
| Manager routed wrong or you want a reassessment | `islo factory line-run ask` |
| Deploy returned 422 or "Extra inputs are not permitted" | Unknown key; diff the manifest against `islo schema factory --short` / `islo schema job --short` |
| Line runs a stale job version after a job redeploy | Redeploy the line; it pins `job_version_id` at line deploy time |
| Schedule reverted after a deploy | The schedule was created outside the manifest; move it into the line `[trigger]` |
| Run stuck at a decision | `islo factory line-run status`, then stop, retry, or steer as fits |

For trigger and provider failures, follow the [integrations skill](../../integrations/SKILL.md#check-connection-status) for the connection check and the [chat connection gate](../../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards) for connect cards and waiting.

## Debug loop for a failed stage

```bash
islo factory line-run status <run-id>
islo factory line-run events <run-id>
islo job event <command-id>
islo ls -a
islo ssh <sandbox-name>
islo logs <sandbox-name>
```

`events` names each stage attempt and its steps; each step carries a compute command id. `islo job event` shows that step's exit code, error detail, and output tails. When the tail is not enough, the sandbox itself (if still alive per its lifecycle policy) has the full story via `ssh` and `logs`.
Stage sandboxes belong to job identities, so use `islo ls -a` to find them by `<agent>-<line_run_id>` or the stage's `sandbox_name`. An empty plain `islo ls` does not establish that a stage sandbox is absent.

Once the aggregated debug API ships, `GET /factories/{ref}/line-runs/{run_id}/debug` returns the joined per-stage view with a failure summary, and `GET /factories/{ref}/line-runs/{run_id}/logs?stage=&step=` resolves full step output. Prefer them over hand-joining events when available.

## After fixing

After an Agent update, start a fresh Line run. Retrying an already visited stage keeps the Agent configuration that run first resolved.

Only when explicitly asked to maintain an existing Job, deploy its updated version, update its existing Line binding, validate, redeploy, and start a fresh run. Follow the [Agent-only capability boundary](../../islo-create-lines/SKILL.md#agent-only-lines). After a Machine update, wait for the Machine to return to ready before starting a fresh run.

Follow [Waiting for line runs you start](../SKILL.md#wait-for-line-runs) for the fresh run, then verify its final outputs before continuing the original task.

## Parallel groups

These controls need CLI v0.93.0 or newer; check `islo factory line-run steer --help`.
The examples use `plan -> [backend, ui] -> review` from
[line-manifest.md](../../islo-create-lines/references/line-manifest.md#parallel-groups-and-joins), whose members declare `input`.

```bash
# Redo both members, each with its own params (an object keyed by stage name)
islo factory line-run steer RUN_ID backend ui --params-file - --reason "Revise both" <<'EOF'
{"backend":{"input":"Revise the API"},"ui":{"input":"Revise the UI"}}
EOF
# Redo one member; backend keeps its last outputs
islo factory line-run steer RUN_ID ui --param input="Address the review" --reason "UI only"
# Run one Agent stage once per item
islo factory line-run steer RUN_ID STAGE --fanout '["api","web"]' --reason "Run once per input"
```

- Send only params the stage declares; the server rejects others. `--param`,
  `--param-json`, and `--fanout` work with one stage only.
- A multi-stage steer runs the stages in parallel. It cannot repeat a stage or
  name `done`, `wait`, or `fail`. Each stage counts toward `max_iterations`.
- Steering one member clears that stage and the stages after its group; its
  siblings keep their results. On success the stage takes its own matching
  route, otherwise a join that covers it. If it fails, the run parks.
- `--fanout` takes a positive count or a non-empty list, for one Agent stage and
  this visit only. A list fills each copy's `input`, so the stage must declare
  `input`. Each output becomes a list in item order, so the next stage must
  accept arrays. `max_fanout` and `concurrency` still apply. Retry reuses the
  override; a later steer without it uses the manifest `fanout`.
- When members fail, the decision's `routing_context.failed_stages` lists
  `{stage, error_code, reason}` and `stage_results` lists every member. `retry`
  reruns only the failed members, each with its own params.
- `stop` during a group interrupts running members, skips the join, and leaves
  the run `stopped`. Members may not have succeeded. A later `steer` continues it.
