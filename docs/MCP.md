# NX operator MCP server

Decision D24. The platform's own MCP surface is `scripts/nx_mcp.py`: a
dependency-free stdio server implementing the Model Context Protocol
(initialize, tools, resources, prompts) so Claude Code, Codex and Muse
can inspect and steer NX Engineering Core through the same records the
owner console uses. It follows [the agent interface standard](../standards/mcp.md):
deny by default, filtered discovery, no generic shell/database/credential
tools, and server-side scope enforcement rather than annotation trust.

## Scopes

- `NX_MCP_SCOPES=read` (default): read tools only. The write tool is not
  listed and is denied if called.
- `NX_MCP_SCOPES=read,write`: additionally allows `nx_task_create`.

## Tools

| Tool | Scope | Effect |
|---|---|---|
| `nx_status` | read | Health, deployed revision, central repo, linked project repos, profiles, MCP scopes, release-queue counts. `deployment_authorized` is always false here. |
| `nx_release_queue` | read | NX01–NX25 with status, owner and next acceptance test; optional status filter. |
| `nx_team_plan` | read | Plan-only expert team for a profile + workflow. Invokes no model. |
| `nx_experts` | read | Registered expert ids and titles. |
| `nx_tasks` | read | Latest console tasks from the shared office journal (`NX_DB`). |
| `nx_task_create` | write | Records a manual task in the shared journal. Requires a stable `idempotency_key`; replaying it returns the original task instead of duplicating. Executes no code, calls no provider, approves nothing. |

Resources expose the written handoff (`nx://start-here`, `nx://release-queue`,
`nx://continuity`, `nx://project-record`, `nx://mcp-standard`, `nx://coolify`)
so a fresh provider session starts from Git, not chat history. The
`nx_continue` prompt emits the portable continuation request.

Authenticated dispatch envelopes exist outside MCP (D25, `scripts/nx_dispatch.py`); MCP does not issue or verify them yet. Deferred by design (recorded, not silently absent): provider execution,
repository scanning, code edits, PR creation, approvals and releases through
MCP. Those require NX10 authenticated dispatch, NX11 sandboxed worker and
NX12 budgets first, plus per-action owner approval bound to exact inputs.

## Client configuration

Run from a trusted Core checkout. Keep `NX_DB` pointing at the console
journal only on a machine authorized for operator records; otherwise omit
it and task reads return an explicit empty note.

```json
{
  "mcpServers": {
    "nx-engineering-core": {
      "command": "python3",
      "args": ["/path/to/nx-engineering-core/scripts/nx_mcp.py"],
      "env": { "NX_MCP_SCOPES": "read", "NX_DB": "/path/to/private/office.sqlite" }
    }
  }
}
```

Enable `read,write` only for the owner's own client. Audit lines
(tool, decision, scopes; no payloads) go to stderr, never stdout.

## Repository linking

The console and MCP share one linking model. `NX_CORE_REPO` names the
central repository (default `wa1eeed/nx-engineering-core`). Each entry in
`NX_PROJECTS` may carry `repo: "owner/name"` alongside `profile` and
`auto`; the console shows the link and MCP `nx_status` reports it. A repo
link is identity and navigation only — it grants no file access. Scanning
still requires a trusted read-only checkout mounted at `/projects/<id>`
(see [Coolify runbook](COOLIFY.md)). GitHub write access (branches, PRs)
remains future work under a narrow GitHub App installation per repository,
per [the control-plane contract](CONTROL_PLANE.md).

## Managed service execution on the VPS (D57)

The following tools are the current HTTP MCP service path, distinct from
the offline stdio server above. See [Managed services](MANAGED_SERVICES.md).
The named client needs a write-scoped token, its own authorized GitHub
access and a running execution session. No model API key is needed.

| Tool | Scope | Effect |
|---|---|---|
| `nx_service_request` | write | Project + title + note + idempotency_key, automatic routing unless an explicit flow is supplied. |
| `nx_work_claim` | write | Optional project/pipeline; returns the next eligible task or waiting. |
| `nx_work_progress` | write | task, claim_id, seq, note; renew the lease and record factual progress. |
| `nx_work_finish` | write | task, claim_id, seq, state, evidence, optional learning object; advance after all stage peers finish. |
| `nx_learning` | read | List private learning candidates for review and preparation of a scoped PR. |
| `nx_learning_review` | write | Owner-directed decision: `id` or `all=true` plus status accepted-for-pr/dismissed. Approval only permits preparing a reviewed central PR; nothing auto-applies. |

The new write tools require POST, not the legacy GET compatibility route.
Read-only tokens are denied writes and write tools are omitted from discovery.
Credentials remain in the client's secure configuration. Use one token per
executor. On a lost response to claim, retry to retrieve the existing claim;
use sequence returned by progress. On completion response loss, retry with
the same sequence. Documentation requires a learning object of kind skill,
component, standard, reference, project-knowledge, or none with reason.
Candidate scopes are global, sector, project, experimental. Record only
sanitized evidence. Never automatically merge or deploy.
