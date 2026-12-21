# D77 — Owner-operated staging pilot (no production changes)

The production office stays on its current branch and storage until the pilot passes.
This document describes an isolated deployment, not an assertion that workers are live.

## 1. Create a disposable private pilot repository

Use a new owner-authorized repository, e.g. `OWNER/nx-engineering-pilot`, not Core
and not a product. Initialize its default branch with a synthetic README and
a GitHub Actions workflow named exactly `NX Pilot Documentation CI`. Example:

```yaml
name: NX Pilot Documentation CI
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
        with:
          persist-credentials: false
          fetch-depth: 0
      - run: git diff --check HEAD^ HEAD
        if: github.event_name == 'pull_request'
      - run: test -s README.md
```

The CI is only a bounded documentation fixture, not a product quality benchmark.
Use a GitHub ruleset requiring that check; restrict main writes. Author has permission
only to create a branch and draft PR on this repository. Reviewer has read-only
repository access. No customer data or secrets in the repo.

## 2. Deploy a separate Coolify application (owner-operated)

Create a new resource using the **same Core repository but the reviewed PR #57
branch** `fix/d77-independent-execution-quality` (not main). Use its Dockerfile,
port 8080, a fresh named persistent volume mounted at /data, a distinct HTTPS
hostname and separate private settings. Disable automatic deployment for the
pilot to keep its revision fixed. Never attach the production /data volume.
Set these variables for the new resource only:

| Variable | Value |
|---|---|
| NX_EMAIL | Owner login for staging |
| NX_PASSWORD | Unique private staging password, not reused |
| NX_ORIGIN | Staging origin, e.g. https://staging.example |
| NX_REVISION | Full reviewed PR head SHA as Docker build argument |
| NX_QUALITY_PROJECTS | pilot |
| NX_QUALITY_WORKFLOWS | JSON, e.g. {"owner/nx-engineering-pilot":["NX Pilot Documentation CI"]} |
| NX_GITHUB_WEBHOOK_SECRET | Fresh random private shared secret, at least 32 characters |

Do not copy or expose any production token. Generate separate pilot tokens
in the staging console. Verify /health revision equals the actual deployed
commit and journal/provider counts belong to the new storage. Check the
build commit in Coolify as well as /health (NX_REVISION is an operator-supplied
build argument, not a cryptographic attestation). Link only project ID
`pilot` with the disposable repo in the project settings. Configure its GitHub
webhook to the staging HTTPS /webhooks/github with the same private webhook
secret; select pull_request and workflow_run events. Check real delivery status.

## 3. Start two separate subscribed workers

Create two dedicated, unprivileged private Linux worker accounts (no production
mounts, unrelated repository access, Docker socket or private customer data).
Use reviewed CLI builds and privately log in once with the existing Codex and
Claude subscriptions, respectively; do not request or use model API keys.
Set up least-privilege Git authorization on the corresponding worker. Clone
the Core branch at the exact reviewed revision into each account's
~/nx-engineering-core. In staging settings create two named write-scoped MCP
connectors (MCP write is necessary for claim/finish, not general Git write access):
Codex family execute-only, Claude family review-only. Never share tokens in chat.

As each worker, create ~/.config/nx-executor/documentation.env with owner-only
permissions (chmod 600), e.g. using a private terminal editor:

```ini
NX_MCP_ENDPOINT=https://staging.example/mcp
NX_MCP_TOKEN=FRESH-STAGING-TOKEN
NX_EXECUTOR_PROJECTS={"pilot":"OWNER/nx-engineering-pilot"}
NX_WORKER_FAMILY=codex
NX_EXPECTED_OFFICE_REVISION=FULL-REVIEWED-40-HEX-SHA
```

Set family to claude and use its separate token on the other account. The
systemd environment file is not a shell script. Ensure the authorized CLI
executables are available on the service PATH. Test by running preflight
from the dedicated account with those values securely exported in its shell:

```sh
python3 ~/nx-engineering-core/scripts/nx_pilot_worker.py --check
```

To start the persistent worker, install this user service:
```sh
mkdir -p ~/.config/systemd/user
cp ~/nx-engineering-core/deployment/executor/nx-documentation-pilot.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now nx-documentation-pilot.service
systemctl --user status nx-documentation-pilot.service
```

An administrator may need user linger enabled for the worker account. No automatic
restart on failure: reconcile branch/PR/lease first. Stop with
`systemctl --user disable --now nx-documentation-pilot.service` and revoke only
the corresponding staging connector if abandoning the test.

The launcher first matches the staging build SHA, project link, explicit single-project
quality rollout, required workflow names, webhook configuration, named connector family
and capability. It rejects existing active/blocked leases; then verifies subscription
login and Git access. It claims only strict documentation tasks on that project.
A successful check does NOT establish actual webhook delivery, model execution, or
security isolation (a separate OS user and scoped provider/Git access are prerequisites).

## 4. End-to-end proof before merge

1. Observe recent polling from both independently named connectors.
2. Create a documentation request in project pilot, e.g. clarify setup instructions in README.
3. Inspect actual author branch/diff and draft PR, authenticated CI and exact SHA,
   independently reported QA and final code review, and successful office acceptance.
4. Test a rejected candidate/rework and no replay after interruption; use a synthetic
   change only. Retain private audit evidence; do not merge the pilot PR automatically.
5. Record exact proof in Core PR #57 before production merge. Subsequent general code
   implementation, preview/browser and broader project pilots remain separate gates.

The owner publishes production only after review, backups, and a staged rollout plan.
