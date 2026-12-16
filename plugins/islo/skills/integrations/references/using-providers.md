# Use connected providers

Check the provider with the [connection status check](../SKILL.md#check-connection-status) before calling it. Islo sandboxes have gateway-managed credentials injected as environment variables. Phantom tokens are exchanged for real credentials on allowed outbound requests.

Never look for credentials on disk, including `~/.config/`, CLI token files, or provider configuration directories. Never run login flows such as `gh auth login` or `glab auth login`. Use the injected credentials directly and keep token values out of logs and files.

## GitHub

The `gh` CLI is pre-authenticated when GitHub is connected. Use it directly:

```bash
gh pr view 123 --repo owner/repo
gh api repos/owner/repo/pulls/123/comments
```

For authorized comments or reviews, follow the agent's GitHub identity and signing instructions:

```bash
gh pr comment 123 --repo owner/repo --body-file /tmp/pr-comment.md
gh pr review 123 --repo owner/repo --approve --body-file /tmp/pr-review.md
```

## GitLab

The `glab` CLI is pre-authenticated when GitLab is connected. Use it directly; git to `gitlab.com` needs no credentials. A pull request is a merge request:

```bash
glab mr view 12 -R group/app
glab mr diff 12 -R group/app
glab api projects/group%2Fapp/merge_requests/12/discussions
```

For an authorized note, or a merge request from a pushed branch in the checkout:

```bash
glab mr note 12 -R group/app -m "$(cat /tmp/mr-note.md)"
glab mr create --title "Fix login" --description "$(cat /tmp/mr-description.md)" --yes
```

## Linear

Use `$LINEAR_API_KEY` with GraphQL at `https://api.linear.app/graphql`. There is no `linear` CLI. Always build request variables with `jq`; never interpolate comment text into a shell `-d` string. Do not use `issueSearch` or `IssueFilter.identifier`.

`issue(id:)` accepts an identifier or UUID:

```bash
ISSUE_KEY="ISL-123"
jq -n --arg id "$ISSUE_KEY" '{query:"query($id:String!){ issue(id:$id){ id identifier title description url state { name } comments { nodes { body user { name } } } } }",variables:{id:$id}}' | curl -s https://api.linear.app/graphql -H "Content-Type: application/json" -H "Authorization: Bearer $LINEAR_API_KEY" --data @- | jq .
```

For an authorized comment, fetch the issue first. `commentCreate.issueId` requires the UUID from `.data.issue.id`:

```bash
ISSUE_UUID="<uuid from fetch>"
jq -n --arg id "$ISSUE_UUID" --arg body "Your comment here." '{query:"mutation($id:String!,$body:String!){ commentCreate(input:{issueId:$id,body:$body}){ success } }",variables:{id:$id,body:$body}}' | curl -s https://api.linear.app/graphql -H "Content-Type: application/json" -H "Authorization: Bearer $LINEAR_API_KEY" --data @- | jq .
```

For a multi-paragraph comment, write the Markdown to a file and use `--rawfile body /tmp/linear-comment.md` instead of `--arg body`.

## Jira

Use the [site lookup](../SKILL.md#check-connection-status) first: call `islo api /integrations/jira/sites`, match the requested hostname in `items`, and require `state == "active"`. Follow `next_cursor` if needed. If no active site matches, ask the user to connect or repair it under **Settings → Integrations → Atlassian → Workspace → Jira sites**, then repeat the lookup. The cloud ID comes from the response, not from the user.

Build the REST base from the active matching item's `cloud_id`. In a sandbox, send **no Authorization header** and no token: the gateway supplies the tenant's Islo Jira app credential for that active site.

```bash
# Set this from the matching active item returned by the site lookup.
jira_cloud_id="<cloud_id>"
jira_base_url="https://api.atlassian.com/ex/jira/${jira_cloud_id}/rest/api/3/"

# GET /myself: inspect the app identity.
curl -sS "${jira_base_url}myself"

# POST /search/jql: read issues (the POST performs a search, not a write).
curl -sS "${jira_base_url}search/jql" \
  --json '{"jql":"project = DEMO ORDER BY updated DESC","maxResults":10,"fields":["summary","status"]}'
```

The gateway rejects direct `https://<site>.atlassian.net/rest/api/3/...` REST URLs. Always use `https://api.atlassian.com/ex/jira/<cloud_id>/rest/api/3/`; knowing the hostname alone does not authorize a site. Gateway credentials remain limited to active sites connected to the caller's tenant.

The app acts as itself: `/myself` identifies an `accountType: app` user, not the human who started the run. Jira project access and actions use the app's permissions. Connection status does not authorize external writes.

## Other providers

To find available environment variable names without printing their values:

```bash
compgen -e | grep -iE '(api_key|token|secret)' | grep -v '^_'
```

Use the appropriate variable in the provider's HTTP client or SDK. Variable presence is not connection evidence; use the [status check](../SKILL.md#check-connection-status). Gateway host allow rules and authentication profiles are covered in [gateway-integrations.md](../../platform/references/gateway-integrations.md).
