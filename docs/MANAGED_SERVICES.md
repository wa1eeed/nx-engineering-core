# Managed services and continuous learning

Decision D57. The owner can request a service in plain Arabic or English from the virtual office. The service requires an explicitly linked target repository. Only the project, goal and optional details are required. The project's registered profile selects scoped skills. The server classifies the request using the versioned rules in [nx_service.py](../scripts/nx_service.py); the matched signals are recorded in the request. For an unknown goal, the triage workflow asks the Technical Lead and Product Manager to clarify scope before code changes. Additional matching domains add relevant specialists at the preparation stage. The owner can override the primary workflow in advanced options.

## Execution

The owner approved MCP-only expert execution (D53). No AI API key or model budget is required for this service path. MCP is an incoming interface: connecting a named token does not start a model or establish persistent compute. A connected external execution client must be running and poll or otherwise call the work API. An optional external polling runner is now included; it must be configured with an authenticated, trusted provider adapter and run continuously for unattended execution. It has not been connected to a live provider. The office does not send a request to ChatGPT, Muse or Claude just because their token exists.

1. Create an idempotent request using `nx_service_request` or the office's request form. The service immediately records all stages, and only the first stage is claimable.
2. An authorized named MCP executor calls `nx_work_claim` to obtain the next task. The returned packet includes the target repo, role instructions, skill paths, design sources, routing signals, original brief and previous-stage evidence. Read the actual project constitution and context first. Explicit owner task scope and separately granted repository access are still required. Inspect the current source branch before editing.
3. The executor checks out the target using its own authorized GitHub connection, uses a feature branch and prepares a reviewed PR. A role's title confers no GitHub permissions. If the repo is unavailable, return a blocked result. For ambiguous triage, return findings or block pending clarification; do not guess a product change.
4. Call `nx_work_progress` with the current task ID, claim ID, latest sequence and short factual activity. It extends the 30-minute lease and writes an event. Report activity such as inspecting components, running tests, or opening a PR; do not emit private deliberations, credentials, raw logs or customer data. A client can continue claiming until the service is complete.
5. Call `nx_work_finish` with state `done` or `blocked` and verifiable evidence (branch/PR/commit, test results, known limitations). Done automatically opens the next stage once all peers have finished. A claim records the named executor and uses optimistic sequence checks; replay returns the same completed result. The system serializes managed assignments across canonical repository names, including case-insensitive project aliases to avoid concurrent code edits. Different projects can be worked on by different tokens. This is task coordination, not automatic independent review, merge, production deployment or an assurance result.
6. An expired lease, revoked named executor token, or changed target repository/profile becomes blocked. The original claim identity is retained for reconciliation. Before an owner reopens it, inspect actual branches, side effects and missing results. Never blindly retry repository changes. A connected token with no work does not show an active expert.

## Continuous learning

Use [the global learning skill](../skills/nx-engineering-learning/SKILL.md) on every service. During completion any expert may propose learning. Documentation must provide an explicit assessment, including a reason when nothing reusable was found. Candidates persist in the private office database and are displayed in the knowledge library.

- **Skill** — repeatable method, prerequisites and measurable acceptance.
- **Component** — reusable implementation with source path/revision, rights, dependencies, examples, tests, compatibility and migration.
- **Standard** — proposed shared expectation with rationale and evidence.
- **Reference** — curated source, licensing and intended expert roles.
- **Project knowledge** — project architecture, choices, API and operating details kept in its own repository, including `docs/nx/PROJECT_CONTEXT.md`, ADRs, README, API contract, changelog and handoff where relevant.

The proposal records global, sector, project or experimental scope, source and summary. Sensitive or proprietary knowledge stays in the target/private repositories; public Core contains only approved shared guidance and distributable assets. The owner reviews the proposal in the console; `accepted-for-pr` means the executor may prepare a reviewable PR for the appropriate repository, following the [control-plane lifecycle](CONTROL_PLANE.md). The dashboard does not publish a skill itself. Use versioned registry changes, independent review and targeted sync PRs; verify each applied manifest. No automatic updates to unrelated products.

## Owner-facing office

The central view shows all roles across departments, selected service, next claimable tasks, stage completion, named executors and factual progress/activity. SSE journal events and heartbeats distinguish a quiet office from stale connection. An idle or merely registered provider has no animated work indicator. An actual running claim has a text activity equivalent and animated desk elements, with reduced motion supported. All recorded evidence remains accessible via the task record.

## Source ownership and current limitations

Admin Hub elements are banned from console/platform design by owner direction (D68) and its registry source is held; design uses registered team sources (AffectUI, Claude-Office, agents-office patterns only). Historical analysis: [design analysis](ADMIN_HUB_ANALYSIS.md); reuse rules: [code reuse policy](CODE_REUSE.md). Native Arabic/Latin Tajawal WOFF2 and license are served locally. The new office visualization is a dedicated application-specific view, aligned with those components. No unrelated project repository was edited. Browser visual comparison, provider client polling and successful private IBP pilot remain explicit acceptance steps if not yet evidenced.

## Optional unattended MCP runner

`scripts/nx_mcp_runner.py` is a dependency-free Linux/POSIX polling client. It uses the existing named MCP token from the runner's secret environment, rejects redirects, and requires an explicit linked project. It does not use model APIs, start a ChatGPT conversation, or assume compatibility with any specific vendor executable. Deploy it separately from the office only when the owner has configured a trusted authenticated provider adapter.

```sh
python3 scripts/nx_mcp_runner.py --endpoint https://YOUR-OFFICE/mcp \
  --project YOUR-LINKED-PROJECT -- /absolute/path/to/approved-adapter
```

The configured adapter reads a single full claim packet as JSON on stdin, reads the repo using its own approved access, follows the role/skill instructions, and outputs one JSON object on stdout: `{"state":"done","evidence":"PR/commit and test evidence","learning":{"kind":"none","summary":"Reason if no reusable learning"}}`. A blocked adapter returns `state: blocked` and a factual explanation. The executor token is stripped from the adapter environment. The runner submits progress while the child process is alive, checks the response, and stops on interrupted work, invalid output, or a previously active claim. No blind retry; reconcile branch and side effects first. Use `--once` for a single claim. The adapter must implement its own provider authentication, permission sandbox, project verification, and role-specific factual progress. It must never merge, deploy or publish private data without owner approval. The included fixture only proves the runner's contract; a native provider adapter and real-provider acceptance are still required.

## Review and acceptance evidence

Independent session reviewers used NX design/interaction, systems/MCP and QA role instructions. Their findings were applied: a connected floor plan with distinct room colors and workstations, collapsed composer after submit, real activity and stage transition motion, keyboard dialog focus, expired-claim uncertainty, accurate registered-versus-executing provider status, repo alias locks, project-remap blocking, token revocation blocking, idempotency mismatch rejection, and redacted request-query logs. The rules classifier is intentionally deterministic; multi-domain negative wording goes to triage and may still require owner clarification. It is not a semantic language model. Browser tests used isolated fixture DBs; desktop/mobile, 21 seats, two tabs synchronized over SSE, progress, font loading, and completion were observed. An independent synthetic documentation workflow and eight-actor lease race passed. This is not proof of live model execution or product change review.

**Deployment gate:** preserve the existing SQLite volume and env; run the staging/container checks, perform a live console review after deployment and a limited owner-approved real-provider task. Do not assume a registered token is online.

## Intelligent Design Resource Selection (owner-approved)

The owner specifies the desired outcome, not a library list. Every newly
created managed assignment for a design role or frontend engineer receives
an immutable `design_policy` snapshot with the relevant scopes, catalog
candidates, status, license hint, guidance and required report. Office and
enterprise work includes operational React patterns (including AffectUI);
mobile work prioritizes mobile-compatible references rather than automatically
adopting web-only components. The external execution client evaluates the
shortlist and existing product design system. It is not a semantic model
inside Core and no external dependency is installed by the selector.

Before `nx_work_finish(state=done)`, return the following additional
`design_review` field (example is illustrative):

```json
{
  "selection_reason": "Preserve the existing design system; use agent-specific activity patterns only.",
  "project_evidence": "Path to design decision, rendered review or feature-branch patch",
  "considered": [
    {
      "source": "flohoeller/affectui",
      "decision": "reference",
      "reason": "Evaluate the tool-call card pattern without importing a paid component"
    }
  ]
}
```

Allowed decisions are `reference`, `not-applicable`, `deferred` and
`applied`. The last means actual source component adoption and requires
`component`, `revision`, `license` and `implementation_evidence`.
Reference-only and held sources cannot be marked applied; held sources are
excluded from the shortlist. A valid report may choose existing project
components with reasons and no imported code. The server rejects missing,
unknown, duplicate, unscoped or malformed evidence for gated done results.
A blocked task remains reportable even when the design review is incomplete.
Prior reports pass to later experts; the task detail displays the choices
and evidence. Design reviewer must independently evaluate the actual rendered
work and challenge unsupported adoption claims. Server validation confirms
the report shape, not the truth of its claims or license legality.

Newly created managed work uses this contract; pre-existing tasks keep
their original contract. A direct Claude Code, Muse, Codex or other provider
session must read current Core standards/skills (or an approved synced
release) and record equivalent decisions in the project's docs/PR. Existing
project snapshots are never silently rewritten. AffectUI is also assigned
to the motion, design-system and design-review roles; only the license-verified
free source components are eligible for consideration, not unapproved Pro
assets. No provider-specific API subscription is required or enabled.

## Intelligent selection for every expert (owner instruction 2026-12-20, D58)

Intelligent Design Resource Selection is not design-only. Every expert, in
every project with agents, intelligently selects the best methods, practices,
skills and registered sources for the task from their recorded expertise and
the registry, and records considered/applied/deferred decisions with evidence
in the task report or project decision record. AffectUI
(flohoeller/affectui, agent-UI patterns) is a primary source for this
platform's console. Agent-office monitoring references W17ant/Claude-Office
and ajsahni/agents-office are registered design sources for the design team;
adapt their monitoring patterns (rooms, desks, presence, live activity) and
improve them, verifying license before copying code. Presence and activity
remain journal-derived only; no simulated work.

## Intelligent acceptance and owner-first requests

The [intelligent engineering contract](INTELLIGENT_ENGINEERING.md) governs all roles and new managed work. The request composer preserves the owner's full goal and generates a short title. Acceptance evidence must describe the correct surface, revision and relevant checks; a missing target must be clarified, not substituted. Pre-deployment work and post-deployment observations remain distinct. Learning proposals must explain what, why, where, approval effect, source and evidence to the owner before approval. Registered connectors and active claims are separate states.

## Root quality solution (D66, owner directive)

Owner writes one sentence; every service request auto-carries acceptance
standards in its brief (`AUTO_STANDARDS` in `nx_engineering_evidence.py`):
NX identity, Intelligent Design Resource Selection, actual-surface and
selector-usage verification, WCAG AA contrast, no-damage scoping, evidence,
and learning. Design stages pass a visual acceptance gate (before/after
rendered evidence, deployed-artifact check after owner deploy; CSS layers
alone do not satisfy a redesign). Reviewer roles are separated from
implementers; same-executor review must be stated plainly, never claimed
independent. Console redesign is structural and visibly obvious on every
page (command band, live metrics, live activity ticker in sidebar and
office throughout execution until merge), journal-derived only.
