# Agents and Managers

## Contents

- [Agent examples](#agent-examples)
- [Pair harnesses and models](#pair-harnesses-and-models)
- [Knowledge for declarative content](#use-knowledge-for-declarative-content)
- [Validate and connect Agents](#validate-and-connect-agents)
- [Bedrock models](#bedrock-models)

An Agent is reusable across Lines. It belongs to one Factory and uses one Machine. Check `islo schema agent` before choosing its type or fields:

| Agent type | Use for | Configuration |
|---|---|---|
| Script | Deterministic shell commands, normalization, or handoff logic | `commands`; writes declared results to `$ISLO_OUTPUT` |
| Decision | Typed classification or scoring | `questions` with `choice`, `score`, or other kinds exposed by the schema; optional System One model |
| Prompt | Open-ended judgment, repository work, or tool use | `harness`, `model`, `prompt`, optional effort, Skills, and MCP servers |

Follow the [Agent-only capability boundary](../SKILL.md#agent-only-lines).

## Agent examples

Treat these as shapes and validate them against the installed CLI.

<!-- validate: agent -->
```toml
name = "normalize-ticket"
machine = "ticket-machine"
type = "script"
commands = [
  "jq -c . ticket.json > normalized.json",
  "printf 'output=%s\n' \"$(cat normalized.json)\" >> \"$ISLO_OUTPUT\"",
]
```

<!-- validate: agent -->
```toml
name = "ticket-readiness"
machine = "ticket-machine"
type = "decision"

[questions.readiness]
type = "choice"
instructions = "Classify the ticket readiness."
criteria = { ready = "Implementation can start", clarify = "More detail is needed", blocked = "An external dependency blocks work" }

[questions.confidence]
type = "score"
instructions = "Score confidence in the readiness classification."
criteria = ["The goal is explicit", "Acceptance criteria are testable"]
```

<!-- validate: agent -->
```toml
name = "investigate-ticket"
machine = "ticket-machine"
type = "prompt"
harness = "codex"
model = "openai/gpt-6-sol"
model_provider = "islo_inference"
prompt = "Investigate the ticket in the available repositories and return a recommended implementation approach."
```

The Machine supplies the filesystem, repositories, environment, gateway profile, and lifecycle for every Agent type. Job-only `run_agent` fields and sandbox environment variables do not belong in an Agent configuration.

For a Prompt Agent, recommend a model from the appropriate live catalog, taking capability, cost, and provider connection into account. Do not assume one catalog works for every harness. Its prompt should say what it owns and what it must return, while Line inputs provide task-specific context. Attach repository procedures as Skills or keep them in the repository.

## Pair harnesses and models

The harness determines the protocol, catalog, and host. Confirm the supported `harness`, `model`, and `model_provider` fields with `islo schema agent` before configuring a Prompt Agent or Manager. Use literal harness names supported by that schema.

| Harness | Model selection |
|---|---|
| `codex` | Native OpenAI ids for direct OpenAI routing; compatible ids from `GET /inference/models` with `model_provider = "islo_inference"` |
| `claude` | Anthropic ids for direct routing; catalog ids advertising `anthropic_messages` for Islo inference |
| `cursor` | Discover ids with `agent --list-models` in a sandbox with Cursor auth; the Islo inference catalog does not list Cursor models |
| `opencode` | Bare Islo catalog ids or aliases on the OpenAI-compatible inference endpoint; omit `model_provider` |

Codex uses OpenAI Responses and Claude uses Anthropic Messages. A shared marketing name does not prove protocol compatibility. Do not put Anthropic-only ids on Codex or send Islo catalog ids to direct OpenAI routing. Cursor also omits `model_provider`. For OpenCode, prefer aliases for slash-containing ids so the CLI does not interpret the prefix as a provider name.

Follow the [integrations skill](../../integrations/SKILL.md#check-connection-status) for provider checks and the [chat connection gate](../../islo-chat-cards/references/setup-and-connect.md#integration-connect-cards) for connect cards and waiting. The platform skill's gateway reference covers inference URLs, gateway proxying, and phantom tokens.

## Use Knowledge for declarative content

Knowledge holds conventions, policies, and house rules. Procedural content, including Skills and playbooks, is rejected at Knowledge deploy. Keep procedures in the Machine's checked-out repository or attach them as Skills. Point a short Agent prompt at the procedure rather than copying it.

Use only Knowledge bindings exposed by the live Agent schema, and deploy referenced Knowledge before dependent resources. A Prompt Agent Manager uses its Agent `prompt`, optionally replaced for one Line by `manager.prompt`. Legacy built-in Manager instructions can bind Knowledge only when `[manager]` is absent. Knowledge CRUD is in the platform skill.

## Validate and connect Agents

For a Decision Agent, use only question kinds and model aliases exposed by the live schema and model catalog. Its Line contract may use a fixed state input and one typed output per question; inspect `islo schema factory --short` before binding them.

For a Script Agent, keep commands deterministic and idempotent where retries are possible. Use only the input/output contract exposed by the live Factory schema.

Validate every complete Agent configuration with `islo agent validate` before saving it.

To add an MCP server to the current Agent chat, post an [MCP setup card](../../islo-chat-cards/references/setup-and-connect.md#mcp-setup-cards); the rest of this paragraph is for Line Agents. List every remote MCP server used by a Prompt Agent in the blueprint. An Agent's MCP declaration does not by itself authorize network access: configure the Machine's gateway profile with an allow rule for each required host and an appropriate authentication rule. Connect credentials locally; never paste them into an Agent manifest or prompt. Verify a server's connectivity with an approved, read-only request before the Agent depends on it. A provider connection can still be invisible to sandbox-side reads, so use local CLI status for that check.

The built-in Manager is the default for Line routing. Only a Prompt Agent can be a custom Manager. Use one when reusable routing behavior or a chosen harness/model is needed. Its Agent has its own Machine; prepare that Machine first. The Agent prompt carries reusable policy. A Line-specific `manager.prompt`, where supported by the installed schema, replaces the reusable prompt for that Line. Do not combine a Manager Agent with legacy `[agent.instructions]`; transition instructions describe individual routing decisions. Check `islo schema factory --short` for the currently supported Manager form.

Two Agent stages in one Line run with the same `sandbox_name` share the Machine-backed filesystem, while retaining separate Agent sessions. Every Agent sharing the sandbox must reference the same Machine. This applies to sequential stages; two parallel group members cannot share a sandbox. The default `<agent>-{{line_run_id}}` also collides when the same Agent occupies two members, so give each its own `sandbox_name`. Choose distinct names for isolation. Do not imply that separate Machines can share one stage workspace or that one session's conversation becomes another's context. Pass semantic outputs explicitly between interactions.

## Bedrock models

Amazon Bedrock is available only when `islo api /tenants/regions` returns a region with a non-null `bedrock_aws_region`; it then uses that BYOC deployment's own AWS account. If no region has one, tell the user Bedrock is not enabled for their tenant and do not offer `model_provider = "bedrock"`. If one does, ask whether new Agents should run on Bedrock before defaulting to `islo_inference`: some tenants enable Bedrock to keep every model call in their own AWS account. Only Claude supports `model_provider = "bedrock"` for now. Codex on Bedrock isn't available yet; the web API rejects it, so do not offer or save a Codex Bedrock Agent. Never put AWS access keys, an STS session, or a real Bedrock token in a Machine, Agent, or manifest.

Read the tenant's allowed regions from the sandbox:

```bash
islo api /tenants/regions
```

Find a region with a non-null `bedrock_aws_region`. Discover models from a sandbox **in that compute region**, using its AWS region in the URL. If the sandbox is in another region, explain that Bedrock can only be listed from its region and keep the requested IDs unresolved. Do not guess IDs. `AWS_BEARER_TOKEN_BEDROCK` exists only inside Bedrock Claude runs, including Bedrock chats; it is an Islo placeholder that the gateway strips before signing with the deployment's own IAM credentials. When it is set, use it. If it is missing, do not discover or guess; use an exact ID the user provides, or ask them to run discovery from a Bedrock chat in that compute region.

```bash
curl --fail-with-body "https://bedrock.<bedrock_aws_region>.amazonaws.com/inference-profiles?typeEquals=SYSTEM_DEFINED&maxResults=1000" \
  -H "Authorization: Bearer $AWS_BEARER_TOKEN_BEDROCK"
```

Follow `nextToken` until absent, using `--get --data-urlencode "nextToken=$next_token"` with the same endpoint, system-defined filter and headers. Keep active system-defined profiles. Use the exact returned `inferenceProfileId`; do not invent IDs from display names.

The profile list includes models this account can't call, so filter it before offering one. Use the same token and host. A profile's model ID is its ID without the `us.`, `us-gov.`, `eu.`, `apac.`, `jp.`, `au.`, or `global.` prefix.

1. **Lifecycle.** `GET https://bedrock.<bedrock_aws_region>.amazonaws.com/foundation-models?byProvider=anthropic` returns `modelSummaries[]` with `modelId` and `modelLifecycle.status`. Keep a profile only when its model is listed as `ACTIVE`. `LEGACY` models fail on accounts that haven't used them in the last 30 days, and unlisted models are past end of life.
2. **Access.** `GET https://bedrock.<bedrock_aws_region>.amazonaws.com/foundation-model-availability/<model ID>`, with `:` encoded as `%3A`. Keep the model only when `agreementAvailability.status`, `entitlementAvailability` and `regionAvailability` are `AVAILABLE` and `authorizationStatus` is `AUTHORIZED`.

If either call returns 403, the deployment hasn't re-run setup with these permissions yet. Skip that filter and tell the user the list may include models the account can't use.

3. **Test call.** AWS limits some new models to certain accounts and none of the calls above show it. Before saving an Agent, call the chosen profile once:

```bash
curl --fail-with-body -X POST \
  "https://bedrock-runtime.<bedrock_aws_region>.amazonaws.com/model/${profile_id//:/%3A}/invoke" \
  -H "Authorization: Bearer $AWS_BEARER_TOKEN_BEDROCK" -H "Content-Type: application/json" \
  -d '{"anthropic_version":"bedrock-2023-05-31","max_tokens":1,"messages":[{"role":"user","content":"ok"}]}'
```

A 403 saying the model "is not available for this account" means AWS hasn't enabled it for this account; a 404 means a Legacy or retired model. Offer another discovered model or report the limit instead of saving it.

Choose only `anthropic.` IDs, optionally prefixed by `us.`, `us-gov.`, `eu.`, `apac.`, `jp.`, `au.`, or `global.`, with `harness = "claude"`. Preserve the exact discovered profile ID. Discovery can also list `openai.` GPT profiles; do not select them. Codex on Bedrock needs a permission the BYOC deployment can't grant yet. Other vendors are not supported in this preview.

Save `model_provider = "bedrock"`, `harness = "claude"`, and the discovered ID. Omit effort. Bedrock Agents must run in that compute region: set the region on the Line, or make it the tenant default. The web API supplies `bedrock_aws_region` at dispatch and rejects other destinations; do not save `aws_region` on an Agent or set Machine-wide Bedrock mode variables.

Continue the usual Agent/Line approval workflow. A failed discovery is an access or setup problem; report it and keep the requested model choice unresolved instead of substituting an Islo model. If the user asks for Codex or a GPT model on Bedrock, explain that Codex on Bedrock isn't available yet and offer Claude on Bedrock or another Codex provider. If the requested model is otherwise unsupported, explain that limit and leave the choice unresolved; do not save an Agent with that model or silently substitute another model.
