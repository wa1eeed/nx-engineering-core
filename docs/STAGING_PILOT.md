# D78 — Activate real project execution on the existing office

Owner decision (2026-12-21): no separate pilot repository, synthetic task, or
second Coolify resource is a release prerequisite. Use existing authorized projects
and evaluate actual work continuously. The filename and service name remain for
compatibility. Normal automated tests, independent review, CI, appropriate staging
verification and owner-controlled merge/deployment are still mandatory.

## 1. Existing repository and office

Use the existing Core repository (`wa1eeed/nx-engineering-core`) and existing
Coolify office, `https://nxcore.nx.sa`. Link the actual authorized project ID
in the office; the examples below assume `core`. Never add a duplicate project
if it is already registered. No product repository is granted write access by this
release. Author credentials must be scoped to the chosen repository and branch/PR
creation; reviewer credentials must be read-only. Protect the default branch.

Before owner deployment, back up the existing persistent /data volume and database.
Keep the named volume mounted at /data; do not replace it or reset credentials.
Use main at the reviewed merged revision, Dockerfile and existing HTTPS origin.
Keep existing configuration and add:

| Variable | Value |
|---|---|
| NX_REVISION | Full actual deployed merge SHA, as Docker build argument |
| NX_QUALITY_PROJECTS | Actual linked ID(s), comma-separated; e.g. core, or * for all |
| NX_QUALITY_WORKFLOWS | JSON keyed by lower-case owner/repo; e.g. {"wa1eeed/nx-engineering-core":["NX Core checks","NX office browser acceptance"]} |
| NX_GITHUB_WEBHOOK_SECRET | Private random shared secret, at least 32 characters |

Select only projects whose required CI, authorization and execution capacity are
configured. The default is strict for all projects; an explicitly excluded project
uses legacy handling for new requests and is not independently quality-verified.
Existing strict tasks cannot be downgraded by changing the selection.
Check /health and Coolify build commit match the actual deployed revision.
Configure each selected project's GitHub webhook at the existing HTTPS
/webhooks/github, using the same private secret and pull_request/workflow_run events.
Check delivery status. Keep normal project staging previews for design work.

## 2. Start two separate subscribed workers

Create two dedicated, unprivileged private Linux worker accounts (no production
mounts, unrelated repository access, Docker socket or private customer data).
Use reviewed CLI builds and privately log in once with the existing Codex and
Claude subscriptions, respectively; do not request or use model API keys.
Set up least-privilege Git authorization on the corresponding worker. Clone
the Core main branch at the exact reviewed revision into each account's
~/nx-engineering-core. In office settings create two named write-scoped MCP
connectors (MCP write is necessary for claim/finish, not general Git write access):
Codex family execute-only, Claude family review-only. Never share tokens in chat.

As each worker, create ~/.config/nx-executor/documentation.env with owner-only
permissions (chmod 600), e.g. using a private terminal editor:

```ini
NX_MCP_ENDPOINT=https://nxcore.nx.sa/mcp
NX_MCP_TOKEN=PRIVATE-NAMED-TOKEN
NX_EXECUTOR_PROJECTS={"core":"wa1eeed/nx-engineering-core"}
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
the corresponding connector if stopping the worker.

The launcher first matches the office build SHA, project link, project coverage by the strict
quality rollout, required workflow names, webhook configuration, named connector family
and capability. It rejects existing active/blocked leases; then verifies subscription
login and Git access. It claims only strict documentation tasks on that project.
A successful check does NOT establish actual webhook delivery, model execution, or
security isolation (a separate OS user and scoped provider/Git access are prerequisites).

## 3. Continuous evaluation on actual work

A new genuine documentation request on the selected project is processed by
Codex and independently reviewed by Claude after both workers are running.
Track real branch/diff, draft PR, authenticated CI for the exact revision,
independent QA/final review, rework and owner acceptance. No automatic merge or
deployment. Record actual outcome and corrections in the project repository;
shared learning is a proposal for owner review, not automatic policy mutation.

The native subscribed worker is deliberately documentation-only; read-only project
intelligence uses its separate adapter. General code and design tasks still
require a capable active external MCP executor and, for design, actual preview
evidence. Do not present an idle connector as an active model or count unsupported
work as completed. No claim of live authentication or actual model performance
until real tasks supply the corresponding evidence. Lack of such evidence is a
readiness status, not a requirement to create a separate repository before deploying.

## D79 — Enable scoped development without changing the repository

The same worker now supports selected nonvisual workflows. First keep the
documentation default until the worker and authorization are configured. To
enable engineering, set these additional values in **both** independent worker
accounts' private environment files, using real approved repository directories
(the following paths are examples for Core):

```ini
NX_WORKER_FLOWS=["documentation","engineering","transaction","mcp","security","database","triage"]
NX_EXECUTOR_CODE_ROOTS={"core":["scripts","tests","console/app","console/vps"]}
```

Select only workflows and source/test directories explicitly authorized for that
project; never use a root wildcard. The same project/flow restrictions apply to
both author and reviewer. The worker requires a clean Core checkout matching
the deployed commit before starting, and stops new claims if the Office revision
changes. After owner deploy, update the worker checkout and its expected revision
together, then rerun preflight. Configure read-only GitHub Actions access for the
reviewer's GitHub CLI and scoped Git/PR authorization for the author. No model
API keys.

Code edits are checked for authorized path, regular Git entry, size, text and
obvious secret patterns, but this is not a comprehensive security sandbox or
secret scanner. Separate isolated worker OS accounts, least-privilege GitHub
credentials, CI and branch protections are mandatory. CI must not deploy from
managed branches or expose production secrets. No dependency manifest, workflow,
deployment/credential configuration, hidden files or cross-repository assets
are supported. Existing visual verification still requires a capable external
executor and running candidate evidence. QA must not turn a successful job step
into proof of a scenario it did not observe; block missing scenario evidence.
