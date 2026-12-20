# Continuous engineering design

Status as of 2026-12-20 — proposed operating model. The branch provides offline distribution, role planning, documentation checks and upstream comparison. A plan is a list of participants. None of these tools continuously operates a product. The product owner retains accountability.

## Start from any device

For existing products, start in the authorized product repository. Read its first-read instructions, constraints and ADRs before generated guidance. Record branch, commit and relevant paths. Inspect the installed profile, version and exceptions. If absent, inventory first and preview sync from a pinned reviewed Core checkout. Review the proposed diff on a separate branch before applying. Check generated artifacts and rerun product tests. Never replace local instructions silently. Once installed, use the committed guidance without a permanent local Core checkout.

For new products, record purpose, users, jurisdictions, business boundaries, sensitive data, tenant model, integrations and cost ceiling. Select global defaults plus applicable sector and project skills. Experiments need explicit opt-in and a removal plan. Record architecture, authorization, schema and delivery decisions before the first vertical slice. Include synthetic tests, docs and an operational recovery exercise in acceptance.

For each provider, start a clean session and ask it to identify the governing rule, current workflow, smallest safe change, required tests and unresolved facts. Verify citations against the checkout. If native discovery fails, supply explicit paths and record the limitation. Compare Claude Code, Codex and Muse on the same withheld cases, recording version, cost, correctness and unsafe actions. A role file alone cannot grant tools or execute a task.

## Eight capabilities and their contracts

| Capability | Input and output | Failure behavior |
|---|---|---|
| Discovery | Authorized commit, manifests, ADRs, workflows, data model, code, docs and approved telemetry produce a dated map of services, ownership, dependencies and data flows | Record inaccessible surfaces and stale claims |
| Gap analysis | Map each applicable versioned control to equivalent implementation, missing pieces, conflict or exception | Preserve stronger local rules and escalate incompatible mandatory requirements |
| Continuous improvement | Turn verified gaps into narrow proposals with baseline, goal, tests, cost and recovery | Suppress duplicates and stop on scope drift |
| Engineering health | Show coverage, unknowns, critical blockers, trends and evidence age by domain | No green aggregate over a critical blocker |
| Technical debt | Key issues by project, control and component with owner, due date, priority, dependencies and retest | Reopen on regression or expired exception |
| Shared learning | Extract a generic pattern and synthetic fixture from a verified improvement | Remove confidential information and reject unlicensed material |
| Expert knowledge monitor | Compare pinned sources, route changed material to the relevant specialist for review and evaluation | A changed upstream revision grants no permissions |
| Operations | Authorized worker opens an isolated proposal, collects CI and staging results and records the decision | Stop on permission loss, cost cap, failed checks or uncertainty |

## Evidence and decisions

Record assessment ID, scope, source version, control ID, mandatory or recommended basis, owner, observed commit, environment, timestamp, evidence pointer, verifier and review date. L0 confirms absence after inspection, L1 documents intent, L2 demonstrates implementation, L3 provides passing tests, L4 verifies operation in the relevant environment. Preserve separate evidence for each stage. Unknown means insufficient evidence. Not applicable requires rationale and reviewer. Never infer deployment from a runbook.

Prioritize P0 immediate harm or containment, P1 release blocker, P2 scheduled remediation, P3 optimization and P4 optional experiment. Record severity independently from maturity. Block the affected action when a required approval or critical test is missing. Leave unrelated work available. A time-limited internal exception needs compensating measures, owner, expiry and review. It cannot waive external obligations.

## Delivery and maintenance

1. Separate staging and production identities, configuration, credentials and storage. Rehearse with representative synthetic data. Promote the tested artifact by immutable identifier.
2. Prefer backward-compatible schema expansion, migration, validation and delayed removal. Record restore point, backup verification, acceptable data loss and recovery time. Test restoration separately from application rollback.
3. When writes must stop, announce the window, show a localized maintenance page, enforce server-side write controls across API, mobile, workers and agent tools. Drain in-flight work. Preserve critical callbacks through an approved durable queue or retry contract. Reconcile identifiers before replay to avoid duplicate financial effects.
4. Compare latency, errors, resource use, queue lag, tenant isolation and cost to baseline. Define stop thresholds and rollback owner before rollout. On failure, isolate, revert compatible artifacts or invoke the rehearsed data recovery plan. Verify integrity before reopening writes and clearing the notice.
5. Update English README, changelog, ADRs, database documentation, endpoint contracts, integration guides, runbooks and examples in the same change where affected. For developer access include authentication, quotas, usage accounting, billing errors, versioning, deprecation and sanitized Postman examples. Review internal and delegated MCP authority separately.

## Proposed scheduling and permissions

Run scoped checks on PRs, recovery checks on releases, daily alert triage, weekly dependency and debt review, monthly performance, UX and cost analysis and quarterly resilience exercises. Reassess affected projects after control, source or vendor changes. Deduplicate events by project, revision and control. Use inexpensive checks first, then a scoped model call when useful. Configure spending, retry and concurrency caps before enabling workers. Record actual consumption and stop repeated failures.

Autonomy A0 observes, A1 recommends, A2 creates tracked tasks, A3 proposes tested branches and PRs, A4 merges explicitly allowed low-risk classes and A5 deploys under a separate approved policy. These labels distinguish permissions from L0–L4 evidence. A3 is the proposed target. No level is enabled by this document. Require owner approval for production, financial behavior, tenant boundaries, permissions, destructive changes, sensitive migrations, vendor switches, architecture, pricing and spend increases. Independent review remains necessary where required.

## Pilot and expansion

Use the [IBP pilot](IBP_PILOT.md) with synthetic fixtures. Verify renewal intent, isolation and notification scope. Simulate a documented rollback without restore evidence and expect an unresolved recovery check. Repeat assessment without duplicating work. Compare a second run after remediation and prove that stale evidence reopens the finding. Test a new empty project separately. Roll out by reviewed opt-in PR with a revert path. A future Admin Hub should expose last successful observation, failed jobs, pending approvals, risk, evidence age, cost and measured versus projected savings. Keep portfolio details private.

Sequence operational standards, discovery and gaps, controlled pilot, specialist evaluation, then automated rollout. Do not assign release dates until acceptance evidence exists.
