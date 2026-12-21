# Native execution activation — operator utility (D80)

No new repository, no synthetic pilot, no model API keys, no new deployment of
the office just to run this helper. Use the existing authorized project and
persistent isolated Linux worker accounts. D79 office runtime is compatible.

## Prerequisites — one-time owner/operator work

- On the VPS host, use two dedicated non-root users, one for Codex author and
  one for Claude review. Never use the production application container, root,
  a user with Docker socket access, or an account with unrelated secrets.
  The host must support systemd user services and the Codex sandbox. An
  administrator may enable linger for the dedicated users. Do not disable
  sandboxing to accommodate unsupported hosts.
- Install official Git, Python 3, GitHub CLI and the relevant provider CLI in
  each account; ensure they are available from ~/.local/bin,
  ~/.npm-global/bin or the standard system binary directories. For provider
  login use the existing subscription: Codex `codex login --device-auth`,
  Claude `claude auth login` (not Console/API billing). Complete login privately.
  The Claude CLI must support restricted mode and unattended permission denial.
  Official references: https://developers.openai.com/codex/auth and
  https://code.claude.com/docs/en/cli-reference.
- Configure repository-scoped Git/PR rights for the author and read-only repo
  and Actions rights for the reviewer. A personal GitHub login with unrestricted
  access to all repositories is not a suitable dedicated worker credential.
  Do not share credential or refresh tokens in chat.
- Existing office: link an actual project ID to the authorized GitHub repository.
  Configure the exact CI workflow names in `NX_QUALITY_WORKFLOWS`, and
  `NX_GITHUB_WEBHOOK_SECRET` as a private random value >=32 characters in Coolify.
  Configure the repository's GitHub webhook for workflow_run and pull_request,
  endpoint /webhooks/github, same private secret. Require CI before PR merge;
  never deploy managed branches or expose production secrets during CI.
- Create two **fresh named** office MCP tokens with write scope for
  claim/finish. Classify one Codex execute-only, the other Claude review-only.
  No token sharing between accounts. Revoke any tokens exposed in past chat.

## Install the helper without changing the deployed office

Within each dedicated account, clone the same existing public Core repo to
`~/nx-engineering-core`. Check out the full deployed commit reported by the
office health response and validated against the actual Coolify build. Keep
that checkout clean. If the setup helper is newer than the deployed office,
fetch the reviewed helper commit and extract only the helper into the account's
private home, leaving the worker checkout pinned to the deployed SHA.

Example (substitute actual approved values):

```sh
cd ~/nx-engineering-core
git fetch origin main
git checkout --detach DEPLOYED_OFFICE_SHA
mkdir -p ~/.local/bin
git show REVIEWED_SETUP_COMMIT:scripts/nx_worker_setup.py > ~/.local/bin/nx_worker_setup.py
```

After provider/GitHub authentication, run the helper in the dedicated account
with the actual project ID and approved repo. Example for the existing Core
project (only when it is linked as `core` and authorized):

```sh
python3 ~/.local/bin/nx_worker_setup.py \
  --endpoint https://YOUR-OFFICE/mcp \
  --project core --repo OWNER/nx-engineering-core \
  --revision DEPLOYED_OFFICE_SHA --family codex \
  --flow documentation --flow engineering \
  --code-root scripts --code-root tests --start
```

Use `--family claude` with the other account and its independent token.
The helper prompts in the private terminal for a fresh named MCP token without
echo; it never accepts the secret as a command line argument. Omit `--start`
to configure without claiming. Source roots are explicit permissions, not
suggestions. For an initial documentation-only worker omit code roots and flow
selection. Select code only with project-owner authorization.
The setup performs the deployed-revision/CLI/login/CI configuration preflight
before writing the private environment file and installing the user service.
It refuses to replace an existing setup. On partial failure retain the files,
inspect their local state and reconcile before editing/restarting. Do not
delete or overwrite a live worker's configuration.

## Verify actual operation

The service state alone does not prove useful work. Observe recent independent
polls in the office. New genuine requests must show actual claim and progress,
scoped branch/PR and signed CI receipts, review and documented outcome. If the
office revision changes, the worker stops claiming until the operator updates
the reviewed checkout and expected revision. No visual/cross-repository claim
is supported by the native D79 adapter. No production deploy or PR merge by
the worker itself.
