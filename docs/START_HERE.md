# Continue NX Engineering Core

Read [AGENTS.md](../AGENTS.md) first. This is the public source for shared engineering guidance and offline tools. A solo operator should be able to change providers without losing reviewed decisions. Product repositories retain their own context and approved snapshots. Keep customer material, raw logs, credentials, private decisions and security remediation in access-controlled systems.

## New session checklist

1. Confirm the requested target. For Core changes work here. For a feature in an onboarded product work in that product, start with its own instructions and installed guidance. Never point the installer at Core. A cloud checkout is sufficient.
2. Inspect the working tree, branch, HEAD, open PRs, recent changes and [change history](../CHANGELOG.md). Preserve unrelated work. If the client cannot read PRs, report that limitation. A VERSION file does not establish a published release.
3. Read the [decision history](PROJECT_RECORD.md) and relevant guides below. State the goal, observed implementation, unresolved facts and next test. If the user supplied a narrower goal, follow it.
4. Use a feature branch for authorized edits. Run the checks below. Record actual results, untested paths and next action in the PR using [the handoff template](../templates/HANDOFF.md). Update durable decisions, this handoff, guides and changelog in the same change. Product changes and production operations require separate scope.

## Architecture and ownership

| Question | Authoritative inputs and flow | Boundary |
|---|---|---|
| What reaches a project? | [Profiles](../registry/profiles.json) and [skills](../registry/skills.json) feed [catalog resolution](../scripts/nx_catalog.py) then [sync](../scripts/nx_sync.py) and a project manifest. See [README](../README.md) for preview and drift checks. | Review scope and collisions. Core merges do not change product repositories. |
| Who handles a task? | [Roles](../roles), [expert registry](../registry/experts.json) and [workflows](../registry/workflows.json) feed [team planning](../scripts/nx_team.py). | A plan lists participants. No models are invoked. |
| What does the scanner know? | [Pilot](DESIGN_PILOT.md) covers tracked paths. [Evidence review](EVIDENCE_REVIEW.md) covers bounded content signals and separate Actions outcomes. [Viewer](../design/office.html) reads local snapshots. | Matching text cannot prove readiness. The viewer does not run agents or continuously collect events. |
| How does shared learning work? | [Source intake](UPSTREAM_ADOPTION.md), [design catalog](DESIGN_INTAKE.md), [design system](../standards/design-system.md) and [documentation](../standards/documentation.md). | Only registered monitor sources are compared. Review rights, evidence and target compatibility before reuse. |
| What governs integrations? | [MCP](../standards/mcp.md), [regulatory readiness](REGULATORY_READINESS.md) and [government integration](../standards/government-integration.md). | No credentials, delegated access or formal approvals follow from a role. |
| What remains proposed? | [Continuous engineering](CONTINUOUS_ENGINEERING.md), [control plane](CONTROL_PLANE.md), [client checks](COMPATIBILITY.md) and [pilot protocol](IBP_PILOT.md). | Persistent work tracking, model dispatch, live office, automatic remediation, client conformance and portfolio rollout remain unverified or unimplemented. |

## Verification from Core root

Use Python 3, Node.js and Git. No provider credentials are needed for these commands.

~~~sh
git status --short --branch
git rev-parse HEAD
python3 -m unittest discover -s tests -v
node tests/events.cjs
python3 scripts/nx_team.py ibp enterprise
~~~

The last command should emit a plan-only result. It does not access a product. If a command cannot run, record why. A chat-only client can review supplied files but cannot verify the checkout or push changes without the corresponding tools and permissions.

## Current handoff — 2026-12-20

[PR 1](https://github.com/wa1eeed/nx-engineering-core/pull/1) merged the registry, guidance, planning and local viewer. [PR 2](https://github.com/wa1eeed/nx-engineering-core/pull/2) added evidence triage and job imports. Reconcile subsequent PRs and actual files before relying on this dated summary.

Current pilot: [private review queue](QUEUE.md). Run python3 scripts/nx_rehearse.py. Follow the [launch matrix](LAUNCH.md) for outstanding gates. See [required checks and worker](CHECK_INVENTORY.md) and [continuity log](CONTINUITY.md). The first main observer passed. Scoped return checking is local. Next evaluate clean provider sessions and implement authenticated private assignments. Keep private security follow-up in the affected product. Do not authorize release from local signals.

## Portable opening request

Read AGENTS.md and docs/START_HERE.md from the current checkout. Inspect the decision record, changelog, open work and relevant code. Summarize what exists, what is proposed, and the next verifiable task. Follow the scope I give you. Report any missing access or unrun checks. Preserve private boundaries and leave a written handoff.

## Current console handoff

Start with [release work](RELEASE_QUEUE.md), [console source](../console/README.md) and [continuity log](CONTINUITY.md). Verify authenticated synthetic task persistence across devices before relying on cloud records. Review current PRs and keep the security pilot private.

Latest hosting decision D23 supersedes the earlier hosted console target. Read [the VPS runbook](COOLIFY.md) before any deployment. Keep credentials outside source and verify the deployed revision via `GET /health` (`revision` must equal the reviewed commit, not `unknown`). On 2026-12-20 the dashboard was verified reachable and login-gated read-only, and the full local test suite passed at f486742; NX13 owner acceptance (synthetic task, event stream, redeploy persistence, isolated restore) is the next step, then NX09; NX10 first slice (signed dispatch, D25) is implemented, with key provisioning and console intake remaining. See the NX13 checkpoint in [the continuity log](CONTINUITY.md). Decision D24 adds dashboard/MCP repository linking and the operator MCP server ([MCP](MCP.md)); read it before extending agent access.

## Current operational follow-up (D57)

For console work and product service coordination use [Managed services](MANAGED_SERVICES.md).
The live office and HTTP MCP claim/progress/finish tools supersede older
manual-only descriptions. Provider sessions still run externally. Every
completed service includes continuous learning assessment and private
proposals; promote only through reviewed versioned Git changes. Remain
within D53 MCP-only execution and the target-specific repository scope.

## Design source selection
Automatically evaluate relevant design sources for every design task using
the [managed service selection contract](MANAGED_SERVICES.md)
and the design-system standard. The owner supplies the outcome, not the
library list. Use the private task report or equivalent project decision
record; no automatic dependency installs or project changes are implied.

For new managed tasks and dashboard work, read [Intelligent engineering and owner-facing acceptance](INTELLIGENT_ENGINEERING.md) before implementation. It documents the owner-first request, cross-role selection, target verification, evidence and learning contracts, and the distinction between MCP registration and active execution.

## D77 execution engine checkpoint

Read [Quality engine](QUALITY_ENGINE.md) and [Executor runtime](EXECUTOR_RUNTIME.md)
before working on the runtime. Distinguish a linked MCP connector from a polling
worker, and a verified candidate from live deployment or measured expert competence.


## D80 (2026-12-25)
Read [EXPERT_CONSTITUTION_D80](EXPERT_CONSTITUTION_D80.md) before selecting work; it governs every expert instruction.
