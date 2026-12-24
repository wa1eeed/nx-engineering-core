# NX Office on a private VPS

Deploy the root Dockerfile from a reviewed Core commit. This is a single-owner pilot. It needs no ChatGPT identity, hosted D1, external model subscription or MCP connection. The VPS is the new target. The earlier hosted demo is independent. Do not copy its credentials or use it for operational data.

## Coolify settings

- Application from Git, branch main, base directory /, build pack Dockerfile, Dockerfile location /Dockerfile. Expose internal port 8080. Assign an HTTPS domain and terminate TLS at the trusted proxy. Do not publish port 8080 directly. Configure health check GET /health (200). Preserve Origin, cookies and unbuffered text/event-stream responses. Run one replica.
- Pass the reviewed commit as the `NX_REVISION` build argument so `GET /health` reports `{"ok": true, "revision": "<commit>", "version": "<VERSION>"}`. A revision of `unknown` means the build did not record its source commit; do not treat that deployment as verified. The revision is public source identity only and grants no access.
- Create **persistent volume** mounted at /data before first deployment. SQLite initializes /data/office.sqlite automatically. The image runs as UID 10001. For an existing bind directory give that UID write access only to its data folder. No database service or published database port is required.
- Add runtime variables NX_EMAIL, NX_PASSWORD and NX_ORIGIN. Set the last to the exact browser origin such as https://office.example.org without a path or trailing slash. Use a unique randomly generated password. In the single-value UI paste the literal value, without shell quotes. If using a dotenv editor quote values containing # using the editor's supported syntax and verify the parsed value privately. Never commit secrets or expose them as build arguments. The app fails closed if settings are absent. Changing the email or password requires a restart/redeploy. All sessions expire after eight hours or on restart. Use HTTPS and restrict access at the proxy with MFA/VPN before sensitive use.
- Login throttling is per client IP: 12 failed attempts within 60 seconds lock only that address (first `X-Forwarded-For` entry from the trusted proxy, else the socket peer), and the login page shows a distinct locked notice versus wrong credentials. Keep the app reachable only through the trusted proxy so forwarded headers cannot be spoofed directly.
- Test invalid login, successful login, task creation, team planning, history, logout and persistence after redeploy with synthetic data. Check event streaming in two windows. Review storage policy and backups before operational use. Do not enter regulated data.

## Operating modes

Manual records assignments only. Plan runs nx_team locally using a profile and workflow. It does not provision a repository or call a model. Scan reads the current committed HEAD on a trusted read-only checkout, applies lexical assessment and creates verification tasks for unknown controls once per last seen revision. It does not write to the product. Reads do not pull changes. Keep checkouts updated through a separate trusted deployment process. Project names entered in manual tasks do not grant file access.

Optional NX_PROJECTS runtime JSON example:

    {"demo":{"profile":"generic","auto":false,"repo":"wa1eeed/demo"}}

Projects can also be linked from the console settings page (stored in the journal database, source-labelled `console`, overriding env entries); env `NX_PROJECTS` remains for server-mounted scan checkouts. The optional `repo` field (`owner/name`) links the project repository in the console and MCP status; it is identity/navigation only and grants no file access. `NX_CORE_REPO` overrides the central repository identity (default `wa1eeed/nx-engineering-core`). `NX_MCP_SCOPES` (`read` default, or `read,write`) controls the operator MCP server described in [MCP](MCP.md); the MCP process runs on the operator's client machine against a trusted checkout, not inside this container.

Mount the full trusted Git checkout read-only at /projects/demo, including its .git directory. Ensure the Git working copy is owned by UID 10001 and readable. Do not disable Git ownership protections. Do not mount Docker sockets or production secrets. With auto true the first local check can start immediately and the scheduler checks every five minutes for scans due after 24 hours. No automated external calls, patches, commits, migrations or deployments.

Optional NX_PROVIDERS runtime JSON example:

    {"advisor":{"url":"https://gateway.example.org/v1/chat/completions","model":"approved-model","secret":"NX_KEY_ADVISOR"}}

Configure NX_KEY_ADVISOR separately as a runtime secret. Use only a trusted HTTPS endpoint implementing the chat completions format. Provider mode requires explicit operator consent per request. It sends the selected role guide, title and note. It sends no checkout, previous events or credentials other than the configured provider authorization header. Results are untrusted text for review. Set provider-side quotas and `NX_BUDGETS` caps (see D27); a provider without a budget entry is denied by the console. No native Claude, Muse, MCP or code-writing execution is claimed. Provider subscriptions do not automatically supply API access.

## Recovery and verification

The event journal records actions and decisions. Queued or running requests interrupted by restart are blocked for review, never retried blindly. The UI reads full history, so limit this pilot to small workloads. Use a protected SQLite online backup or stop writes before a volume snapshot. Test restoring to an isolated volume with `python3 scripts/nx_backup.py rehearse <journal> <private-workdir>` (D33); it refuses to overwrite live journals or existing backups. Roll back to the previous reviewed image and compatible data snapshot. The journal is separate from nx_queue. Browser briefs are not signed worker packets. A manual completion is not release approval.

For CI see .github/workflows/core-checks.yml and tests/office_smoke.py. For a local synthetic run use Node 24, Python 3.12 and Git. From console/vps run npm ci and sh build.sh. From root set NX_DB to a private file outside Git, supply the login settings and use NX_ORIGIN=http://localhost:8080 only for loopback testing. Start python3 scripts/nx_office.py behind an isolated network. Use the smoke test only on a disposable database.


## MCP control endpoint

Set `NX_MCP_TOKEN` (≥32 random chars, secret) to enable `POST /mcp` JSON-RPC control (nx_status, nx_tasks, nx_orchestrate, nx_task_create, nx_task_transition) with `Authorization: Bearer <token>`. Without it the endpoint rejects every call.

## GitHub webhooks (NX07)
Set `NX_GITHUB_WEBHOOK_SECRET` (16+ chars) in Coolify, then in each linked
repo add a webhook to `https://nxcore.nx.sa/webhooks/github`, content type
`application/json`, same secret, events: Pull requests, Check runs,
Workflow runs. PR/CI state lands in the journal and office feed; replay is
idempotent per event id + updated_at. Without the secret the endpoint is 503.

## D57 managed service release

Redeploy the reviewed main revision with the existing named persistent
volume on /data, environment and domain. No additional model API keys
are needed. Ensure the authenticated UI loads the local Tajawal font
files and receives SSE heartbeat events. Link an authorized repo in
Projects and create a synthetic service. See [Managed services](MANAGED_SERVICES.md)
for the MCP executor polling/claim protocol and owner learning review.
A registered executor is not a running external model; keep its client
session or runner active if you expect unattended processing.
