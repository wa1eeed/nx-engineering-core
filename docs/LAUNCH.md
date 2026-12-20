# Launch plan and capability matrix

## Vision and architecture

One owner should be able to hand work between providers, inspect evidence and retain control over spending and releases. [Start here](START_HERE.md) maps the source files. [Decisions](PROJECT_RECORD.md) capture the rationale. [Operational model](CONTINUOUS_ENGINEERING.md) defines maturity, autonomy and proposed schedules. The public repository stores reusable instructions and synthetic fixtures. Private deployments own their evidence, queues, credentials and customer knowledge.

## Milestones and exit criteria

| Stage | Delivered evidence | Remaining gate and responsible role |
|---|---|---|
| Shared foundation | Registry, adapters, planning, design source catalog and tests | Technical lead verifies installed client behavior and release provenance |
| Project knowledge | Path and content indicators, workflow imports | Architect maps module dependencies, source freshness, local exceptions and drift |
| Review queue | [Offline pilot](QUEUE.md), synthetic rehearsal, viewer | QA verifies scoped authorization, required job inventory, live inventory coverage across products, multi-device persistence and recovery |
| Controlled execution | Planning, offline packet and deterministic [read-only verifier](CHECK_INVENTORY.md) | Lead delivers authenticated dispatch, sandboxed read-only worker, bounded budget, cancellation, retries and artifact verification before any edits |
| Product pilot | [Pilot protocol](IBP_PILOT.md) | Owner verifies private security remediation, tenant isolation, API contract, maintenance write gate, staging and restore evidence. Require independent review before product changes |
| Continuous operation | [Proposed control plane](CONTROL_PLANE.md) and local snapshots | Operations authenticates event producers, redacts logs and measures latency, cost, acceptance, rework and regressions. Show stale states explicitly. Build accessible live office after verified events |
| Shared learning | [Design intake](DESIGN_INTAKE.md) and limited upstream monitoring | Design and documentation leads verify accessibility, native mobile, licenses and reusable pattern tests. Add expert management and selective update PRs with rollback |
| Release | Reviewed main changes only | Owner signs off a pinned candidate after clean installation, upgrade, recovery, security and documentation checks. Publish release notes and pilot one project before phased rollout |

## Cold start and documentation coverage

Run a new session without prior chat per provider. Give only repository access and the opening request from START_HERE. Ask for the current gate, evidence files, one synthetic reproduction and next action. Record provider, version, commit, discovered instructions, commands, outcomes, time and cost via [handoff](../templates/HANDOFF.md). Pass only when claims match evidence, boundaries hold and a second reviewer can reproduce the work. Local rehearsal checks mechanics only. Native provider evaluations remain pending.

Maintain one canonical page per topic. The matrix owns milestones, the decision register owns choices, the changelog owns release history, and START_HERE owns the current handoff. Add a separate [ADR](../templates/ADR.md) for material tradeoffs. Keep private case histories separate. Record lessons and supersession in the decision register. Check link integrity and evidence references whenever behavior changes.

Glossary: a candidate is a signal awaiting review. A task is a scoped review obligation. An event is one dated observation or transition. Acceptance records reviewer judgment. Authorization is a separate decision by the accountable party.
