# Release queue

Each row is an independently verifiable handoff. Status reflects evidence on 2026-12-20. Ready means the scoped step is demonstrated, not product launch. Partial means remaining work is mandatory within that scope. Planned means no execution claimed. Reconcile this file with [launch gates](LAUNCH.md), [decisions](PROJECT_RECORD.md), [handoff](CONTINUITY.md) and actual PRs. Update the row and evidence when closing a task. Never paste customer details here.

| ID | Capability | Status | Owner | Evidence or next acceptance test |
|---|---|---|---|---|
| NX01 | Shared registry | Ready | technical-lead | Reproduce team plans for all registered profiles using tests/test_team.py |
| NX02 | Product onboarding | Partial | technical-lead | IBP onboarded on isolated branch 2026-12-20: preview/apply/check zero drift, verified context, local rules preserved. Remaining: PR merge, new-product onboarding, upgrade/rollback test |
| NX03 | Project knowledge | Partial | software-architect | Map module dependencies, schemas, business decisions and changed paths against reviewed inventory |
| NX04 | Control coverage | Partial | qa-engineer | Compare unknowns with human findings, test equivalent controls, exception expiry and evidence freshness |
| NX05 | Review history | Partial | backend-engineer | Exercise SQLite lifecycle via scripts/nx_rehearse.py and reconcile scoped cloud records without losing history |
| NX06 | Core check inventory | Ready | devops-engineer | See verified main observer links in docs/CONTINUITY.md |
| NX07 | Product monitoring | Partial | devops-engineer | Dashboard/MCP repo linking implemented (D24): NX_CORE_REPO + per-project repo links. Remaining: pin required checks per authorized product, test missing runs, webhook replay and outages |
| NX08 | Read-only reproduction | Ready | qa-engineer | Run scripts/nx_rehearse.py and verify changed revision rejection |
| NX09 | Provider handoff | Partial | technical-lead | Run isolated Codex, Claude Code and Muse sessions with identical fixtures, record versions and unrun steps |
| NX10 | Authenticated dispatch | Partial | cybersecurity-engineer | Signed assignment envelopes + signed returns implemented (D25): issuer/audience/expiry/revocation/single-use nonce tested. Remaining: per-provider key provisioning and rotation, tenant/role binding, console intake wiring |
| NX11 | Worker runtime | Partial | backend-engineer | Bounded subprocess worker implemented (D26): envelope-gated, rlimits, timeout kill, denial/retry policy tested. Remaining: container/VM isolation, console cancellation, journal-recorded attempts |
| NX12 | Provider budgets | Partial | technical-lead | Daily/per-request caps, reserve/settle ledger and spend reporting implemented (D27), deny-by-default without budget. Remaining: model routing, per-project caps, invoice reconciliation |
| NX13 | VPS console | Partial | frontend-engineer | Dashboard reachable, login-gated, and owner signed in successfully 2026-12-20 (console root reached). Remaining: redeploy with NX_REVISION build arg and verify /health commit, synthetic task + event stream in two windows, redeploy persistence, isolated restore (see CONTINUITY) |
| NX14 | Administration | Partial | product-manager | Validated admin proposals with diff preview and feature-branch-only apply implemented (D28). Remaining: console proposal UI, GitHub App PR creation, scoped rollout and rollback |
| NX15 | Virtual office | Partial | motion-designer | Live SSE events, accessible log, stale/overdue, animated journal-derived presence, office pulse, per-expert performance record and control (D29, D36). Remaining: per-event deep links, richer scene assets |
| NX16 | Expert evaluations | Partial | design-reviewer | Blind calibration harness implemented (D30): hashed outputs, reviewer separation, first-pass/rework/evidence aggregates. Remaining: scheduled provider rounds, regression comparison, console reporting |
| NX17 | Design system | Partial | design-system-engineer | Static design verification implemented (D31): RTL, focus, reduced motion, contrast, live regions. Remaining: browser keyboard/screen-reader/zoom, English LTR story, native mobile, asset/license inventory |
| NX18 | Compliance | Partial | government-integration-specialist | Expiry reminder tool implemented (D32): private obligations, idempotent console tasks. Remaining: applicability evidence per service, source monitoring, console view |
| NX19 | Security review | Partial | cybersecurity-engineer | Close private findings with independent retests before any affected release |
| NX20 | MCP | Partial | mcp-architect | Operator stdio MCP implemented (D24, docs/MCP.md): read tools default, write-scope task creation with idempotency, denial tested. Remaining: delegated third-party surface, HTTP authorization, revocation and client-version matrix |
| NX21 | Operations | Partial | devops-engineer | Backup/restore rehearsal implemented (D33): online backup, integrity, isolated restore, measured. Remaining: staging/production separation, scheduled backups/retention, write-freeze and rollback rehearsals |
| NX22 | IBP pilot | Partial | qa-engineer | Complete one authorized private renewal task through staging, evidence and independent acceptance |
| NX23 | Improvement cycle | Partial | technical-lead | Verify alerts, recurring reviews, sanitized cross-project learning and stale source handling |
| NX24 | Documentation | Partial | documentation-engineer | Handoff-contract validation in CI (D34): links, decision contiguity, queue completeness. Remaining: API/Postman validation, fresh-session exercises per provider |
| NX25 | Release | Planned | technical-lead | Pin reviewed version, verify install, rollback, budget, operational ownership and explicit release decision |
