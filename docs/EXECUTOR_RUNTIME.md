# Persistent MCP executor — private VPS pilot

This is an opt-in worker, separate from the Coolify office. The office does not
host models or launch a chat from an MCP token. Codex CLI uses the owner's
existing ChatGPT sign-in (no model API key). The worker polls the Core HTTP MCP
endpoint, claims a permitted task, calls Codex locally, and submits progress and
structured evidence over MCP. Start with the read-only project-intelligence
workflow; the bundled adapter deliberately cannot perform product edits or
create PRs. Other vetted provider adapters may use the same runner contract.
A registered token is not evidence of a running worker or of model quality.

## One-time provisioning (owner or authorized VPS operator)

On a private Linux runner, create a dedicated unprivileged OS account with
systemd user services, separate from office/production application accounts.
Install Python 3, Git, a reviewed version of Codex CLI supporting
`exec --ignore-user-config --ephemeral`, and optionally GitHub CLI. Clone the
reviewed Core revision into `~/nx-engineering-core`. Do not use a public CI
runner or mount customer databases, production configuration, or Docker socket.
The pilot trusts this private worker account and its tools: environment
filtering is not an OS-level secret isolation boundary.

As that user, run `codex login --device-auth` (or `codex login` if browser
sign-in is available), complete the account authorization privately, and
verify `codex login status` reports ChatGPT. Do not share OAuth credentials
or copy them into Coolify or GitHub. Subscription limits and login expiration
may stop the worker; no API key fallback. Official docs:
https://developers.openai.com/codex/auth and
https://developers.openai.com/codex/noninteractive.

Configure authorized, least-privilege **read-only GitHub access** for the dedicated
worker's Git credential helper. If using GitHub CLI, configure its Git credential
helper only after authorizing the relevant repositories. An office repository
link does not grant Git access. Preflight runs `git ls-remote` on each explicitly
allowed repo. No secrets in URLs, CLI args, or project reports.

Create a fresh dedicated write-scoped MCP connector named e.g. "Codex VPS intake"
in NX Office settings. Keep the bearer only in this worker's private file; revoke
the connector to stop its authority. Do not reuse tokens shared in chats/images.
Use the already deployed office's exact HTTPS /mcp URL.

```sh
umask 077
mkdir -p ~/.config/nx-executor ~/.config/systemd/user
touch ~/.config/nx-executor/executor.env
chmod 600 ~/.config/nx-executor/executor.env
```

Edit that private file with the exact existing endpoint, fresh MCP token and the
approved linked project-to-GitHub-repository map; example placeholders only:

```ini
NX_MCP_ENDPOINT=https://YOUR-OFFICE/mcp
NX_MCP_TOKEN=YOUR-FRESH-NAMED-MCP-TOKEN
NX_EXECUTOR_PROJECTS='{"project-id":"owner/repository"}'
```

Install the user service from the reviewed Core checkout:

```sh
cp ~/nx-engineering-core/deployment/executor/nx-mcp-executor.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now nx-mcp-executor.service
systemctl --user status nx-mcp-executor.service
```

A VPS admin may need to enable linger for that dedicated account
(`loginctl enable-linger <worker-account>`) to keep user services running after
SSH logout. Verify the host's sandbox works; do not disable sandboxing or use
danger-full-access to work around it. The service does not auto-restart an
unexpected failure: reconcile the claim and effects first. After a normal
machine reboot the enabled service starts; an existing active claim is not
replayed. Restore login or repo authorization before restarting. Inspect local
service logs privately; do not publish credentials or product files.

## Owner-facing acceptance

After deployment of the matching office version, the connector shows “استطلاع حديث”
while a genuine authenticated claim poll was recorded within 90 seconds, including
its selected project IDs and flow. “اتصل دون استطلاع” means a connection existed
but has not polled; an old poll is not active compute. A claimed task and fresh
progress are shown separately in the live office. Polling is network/process
liveness, not confirmation that a model ran. Send a single “فهم المشروع” request
from the linked project page; the worker must claim it, actually inspect a
fresh shallow clone at its real Git SHA, furnish ten evidence sections with
existing paths, and complete the acceptance contract before the private map
appears. No product writes, PRs, deploys or published private data in this pilot.

## Execution scope and next gate

The generic runner supports multiple explicitly approved project IDs, plus
optional workflow filtering, and one claim at a time per named token.
The native adapter is intentionally read-only; it rejects all other workflows
before cloning. A different authorized adapter can support implementation tasks
through the same MCP protocol but must provide scoped isolated working copies,
branch/PR authorization, actual test evidence, and safe recovery. Do not
misrepresent this pilot as automated project development. Validate the real
provider account, network, sandbox, Git access and actual report before enabling
a write-capable adapter. Tests use synthetic provider fixtures and do not
log in to any real account; no VPS deployment or real model claim is asserted.

## D78 bounded two-provider documentation worker

The new `nx_documentation_worker.py` is a separate opt-in adapter. It accepts only
strict documentation workflow tasks. Register a fresh Codex execute-only token
and a fresh Claude review-only token, on two distinct unprivileged private worker
accounts, each with its own authenticated provider subscription. Use an existing owner-authorized
project, explicit project allowlist, reviewed branch protection,
required CI webhook and GitHub access. Codex wrapper needs scoped GitHub commit
and PR permission; Claude needs read-only Git access. Do not supply model keys.
Use current CLI builds supporting documented flags (Codex workspace-write,
Claude restricted/plan/read-only tools, strict MCP config). Verify preflight
before starting and verify provider usage/terms for your subscription.

With private NX_MCP_TOKEN, NX_EXECUTOR_PROJECTS and NX_MCP_ENDPOINT configured,
run one of the following on its respective host. These are examples and not
commands run against a real repo in this PR.

```sh
python3 scripts/nx_mcp_runner.py --endpoint "$NX_MCP_ENDPOINT" \
  --project core --flow documentation --adapter-preflight -- \
  python3 scripts/nx_documentation_worker.py --family codex
python3 scripts/nx_mcp_runner.py --endpoint "$NX_MCP_ENDPOINT" \
  --project core --flow documentation --adapter-preflight -- \
  python3 scripts/nx_documentation_worker.py --family claude
```

Wrapper checks real Git status and exact candidate; only markdown under docs/
or root README/CHANGELOG allowed, no symlinks, no staged edits from model, no
obvious secret patterns, bounded changes. Wrapper commits and pushes a unique
non-force branch and creates a draft PR, not merge. Use separate sandboxed
accounts without production mounts, no broad credential access. Secret regex
is not a complete secret scanner; GitHub protection and CI are still necessary.
Claude sees actual candidate diff and the applicable shared skills; the worker
cannot certify arbitrary executable or visual tests, and blocks when unsupported.
Actual login, external push, CI delivery, Claude review and completion are not
tested in the Core fixtures. Native general implementation is not included.

CLI references: https://code.claude.com/docs/en/cli-reference and
https://developers.openai.com/cookbook/examples/codex/build_iterative_repair_loops_with_codex.

For owner-operated activation on the existing Coolify office, use [real-project activation](STAGING_PILOT.md). The dedicated documentation user service checks the exact office revision and one authorized project per worker, without requiring a separate pilot repository.

## D79 — Native nonvisual engineering

The previous documentation adapter filename is retained for compatibility.
Explicit project directory allowlists and workflow selection extend its code
scope; see [activation](STAGING_PILOT.md#d79--enable-scoped-development-without-changing-the-repository).
The MCP runner accepts repeated workflow filters and opts into waiting for
authenticated CI/PR receipts for all review stages. The reviewer fetches exact
run job/step conclusions from GitHub, not raw logs. Those conclusions are not
a substitute for actual functional scenario evidence. The wrapper uses a real
temporary clone, pinned revision and unique managed non-force branch; a draft
PR is the output, never a deployment. Visual work and cross-project reuse remain
unsupported by this bundled adapter; do not schedule them through it. No actual
provider session or external repository mutation was tested by local fixtures.
