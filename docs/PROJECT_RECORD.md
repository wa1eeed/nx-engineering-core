# NX Engineering Core decision register

Historical decisions and current handoff. See [START_HERE](START_HERE.md) for merged work, verification and remaining tasks. This record captures decisions and rationale without private conversation content.

## Accepted direction and status

| ID | Decision and reason | Evidence and remaining work |
|---|---|---|
| D01 | Keep Git as durable context so devices and AI providers can change. Version shared standards centrally and distribute reviewed copies inside project repositories so daily work needs only the product checkout. | [Compatibility](COMPATIBILITY.md), [sync](../scripts/nx_sync.py). Test native discovery on Claude Code, Muse and Codex. No device-specific secret dependency. |
| D02 | Scope skills globally, by sector, by project or explicit experiment to avoid irrelevant context. | [Registry](../registry/skills.json). Preview, check and apply on isolated branches. Automated cross-repository update PRs remain planned. |
| D03 | Extend selected upstream expertise with provenance and licenses to avoid duplicating work. | [Source intake](UPSTREAM_ADOPTION.md). Monitor compares heads weekly after workflow activation. Review diffs, tests and rights before adopting. No automatic instruction changes. |
| D04 | Give each role inputs, responsibility, evidence and handoff. Choose roles per task to limit cost. | [Experts](../registry/experts.json), [plans](../registry/workflows.json). Plans do not execute agents. Blind evaluations, client comparison, independent reviews and runtime enforcement remain pending. |
| D05 | Preserve project-specific decisions and avoid duplicate infrastructure. | Inventory actual rules, blueprint, design, roadmap, schemas, CI and runbooks. Classify each control as documented, implemented, tested or operationally verified with dated evidence. Preserve stricter compatible rules. Resolve conflicts against mandatory controls with owner review. Track exception rationale, expiry and reviewer. Automatic discovery is planned. |
| D06 | Pilot IBP first. Distinguish starting a renewal from issuance and internal notification from customer delivery. | [Pilot](IBP_PILOT.md). Routing tests cover role selection only. Verify actual environment status, recovery and tenant isolation before rollout. Keep sensitive project facts in restricted storage. |
| D07 | Use Admin Hub to manage experts, skills, resources, permissions, evaluations, revisions, approvals and verified activity. | [Control plane](CONTROL_PLANE.md). UI, telemetry, automated distribution and cost collection remain planned. Report unavailable data as unknown. |
| D08 | Separate engineering from product AI runtime. Keep critical financial decisions deterministic. | [Architecture](../standards/architecture.md). LangGraph is a future candidate. CrewAI deferred. CARZ routes provider integrations through NX Connect. |
| D09 | Keep English documentation with the code and prepare external integration material where relevant. | [Lifecycle](../standards/documentation.md), [kit](../documentation-kit/README.md). Product-specific evidence and publishing require separate review. |

## Proposed expansion and handoff

Grow toward specialized leadership, product/design, engineering, operations, security, AI/data, quality and sector roles as observed tasks justify them. The original 64-role outline is a planning estimate. Evaluate dedicated web, SaaS and mobile UX roles under shared design leadership after reviewing design sources. Maintain Arabic RTL and approved brand typography. Avoid importing executable tools through reference links.

Next work covers [operational controls](../documentation-kit/docs/operations/runbook.md), project discovery and conflicts, design specialization, blind evaluations and the IBP pilot. Confirm product onboarding before expanding across the portfolio. For each new decision record date, status, reason, alternatives, scope, superseded decision, owner and proof in an [ADR](../templates/ADR.md). Update this register, [change history](../CHANGELOG.md) and [handoff](../templates/HANDOFF.md) in the same PR. Record unresolved issues and the exact next check.

## D10 — Agent access
Evaluate internal platform operations and delegated third-party use separately for every feature. See [MCP policy](../standards/mcp.md). Role, workflow and worksheet are merged in PR 1. Provisioning, runtime enforcement, live integration tests, SDK and gateway remain product work.

## D11–D14 — 2026-12-20 design review

| ID | Direction | Status and verification |
|---|---|---|
| D11 | Build, maintain, improve and learn even between feature releases. Start with cheap deterministic checks. | [Operating model](CONTINUOUS_ENGINEERING.md). Proposed automation, no runtime or deployment delegation. |
| D12 | Preserve stronger controls and distinguish missing evidence from an absent capability. | Pilot on a private branch, compare with a human inventory and measure missed controls and false positives. |
| D13 | Separate technical security evidence, contractual duties, regulatory admission and authorization to operate. | [Readiness procedure](REGULATORY_READINESS.md). Shared specialist and planning workflow merged in PR 1. No regulator submissions or approval claims. |
| D14 | Reuse reviewed lessons without exposing customer or product evidence. | Require an anonymized example, independent review, license check and target-specific tests before distribution. |

Maintain this as a decision history. Preserve previous entries, record supersession and link material changes to PR, verification and dated owner decision. Keep private deliberations and evidence outside public Git. This is a technical synthesis, not a transcript.

## D15 — Design intake, 2026-12-20

Use a [role-based review queue](DESIGN_INTAKE.md). Separate design guidance, production dependencies, animation engines and reference galleries. Evaluate a shared web foundation and optional office scene before considering distribution. Native adoption requires separate verification.

## D16 — 2026-12-20

Six design specialists, four planning routes, scoped web foundation, path discovery and local snapshot viewer merged in PR 1. See [pilot procedure](DESIGN_PILOT.md). Preserve existing product typography. No fleet-wide writes or autonomous grants.

## D17 — 2026-12-20

[Evidence review](EVIDENCE_REVIEW.md) separates file matches, observed job results and human acceptance. Preserve provenance, avoid attributing checks to agents and keep private findings outside Core. Verify operational readiness independently.

## D18 — 2026-12-20

Keep Core public and store only sanitized, reusable decisions here. Start new sessions from [the maintainer handoff](START_HERE.md). The owner can use an authorized cloud checkout from another device. Use explicit file reads when native instruction discovery is unavailable. Repository access does not convey chat history. Verify each provider independently before claiming automatic discovery.

## D19 — 2026-12-20

Use [a private offline review queue](QUEUE.md) for the first end-to-end exercise. Keep the owner in control and use scoped, dated evidence. A passing job cannot clear an unrelated failure. A changed revision reopens review even if the filenames are unchanged. A local reviewer identifier is an assertion. Require authenticated actors before shared operation. Track unfinished capabilities and clean-session tests in the [launch matrix](LAUNCH.md).

## D20 — 2026-12-20

[Required workflow inventory](CHECK_INVENTORY.md) supersedes single-job presence for queue review. Prefer explicit policy and attempt-specific evidence over release inference from an unrelated success. Keep legacy imports readable. A deterministic reproduction worker can confirm observations but never grant approval. Follow the [handoff log](CONTINUITY.md) for rollout checks.

## D21 — 2026-12-20

Accept structured provider feedback only for the current assignment. A scope match does not authenticate a provider. Keep evidence references private and require an independent decision. See [return protocol](QUEUE.md).

## D22 — 2026-12-20

Use an owner-only console pilot with a public application source mirror, private event storage and a build-time registry snapshot. [Console boundaries](../console/README.md) separate operator decisions from automated actions. [Release queue](RELEASE_QUEUE.md) records owners and acceptance steps.

## D23 — 2026-12-20

Owner selected a self-hosted VPS via Coolify. [Deployment guide](COOLIFY.md) supersedes the hosting assumptions of D22. Keep all operator credentials and product data off Git. Separate recording, local execution and explicitly authorized external review. No automatic code changes or production release.

## D24 — 2026-12-20

Owner direction: NX Engineering Core is to become the integrated system through which NX projects are developed, with the owner dashboard linked to the central repository and to each project repository, and MCP configured for development and control. Implemented first slice: one shared linking model (`NX_CORE_REPO` plus optional `repo: "owner/name"` per `NX_PROJECTS` entry, shown in the console and reported by MCP) and an operator MCP server (`scripts/nx_mcp.py`, stdio, dependency-free) with read tools by default and a single write tool — manual task creation in the shared office journal, gated by the `write` scope and a stable idempotency key. A repo link grants no file access; scanning still needs a trusted read-only checkout. Deferred and recorded in [MCP](MCP.md): provider execution, scanning, code edits, PR creation, approvals and releases through MCP, pending NX10 authenticated dispatch, NX11 sandboxed worker, NX12 budgets and per-action owner approval. GitHub write access remains a future narrow GitHub App installation per repository. Documentation continuity is part of every phase: decisions, evidence, unresolved questions and the exact next step are updated in the same change so another provider can resume from Git alone.

## D25 — 2026-12-20

Authenticated dispatch first slice (NX10): queue packets are wrapped in HMAC-SHA256 assignment envelopes (`scripts/nx_dispatch.py`) bound to issuer, audience (provider id), issue/expiry (60s–7d) and a single-use nonce; provider returns are signed with a separate provider secret and verified against the assignment nonce before queue intake, consuming the nonce so each return is accepted once. Revocation and consumed-nonce state live in a private SQLite file outside Core; secrets (`NX_DISPATCH_SECRET`, `NX_PROVIDER_SECRET`, minimum 32 characters) come from the operator/provider environment and never enter Git. This authenticates the channel, not the findings: returns remain unverified evidence requiring separate human acceptance, and no envelope authorizes edits, approvals or deployment. Remaining NX10: per-provider key provisioning/rotation, tenant/role binding for multi-operator use, and wiring verified returns into the console intake.

## D26 — 2026-12-20

Bounded worker runtime first slice (NX11): `scripts/nx_worker.py` verifies a signed dispatch envelope (D25, audience `nx-worker`, nonce consumed) and runs the deterministic content verifier in an isolated subprocess — scrubbed environment, temporary working directory, closed stdin, capped output, CPU/memory/file-size/open-file rlimits, hard timeout with process-group kill, and a retry policy that never retries denials/mismatches and retries transient failures at most once. Output violating the approval boundary (`approval_granted`/`deployment_authorized` true or review not required) is rejected. This is process isolation on a trusted host, not a hostile-code sandbox: no network namespace, container or VM boundary is claimed, and the checkout must remain trusted and read-only. Remaining NX11: container/VM isolation for untrusted checkouts, cancellation from the console, and queue integration that records worker attempts as journal events.

## D27 — 2026-12-20

Provider budgets first slice (NX12): `NX_BUDGETS` sets per-provider daily and per-request USD caps with input/output token prices; a provider without a budget entry is denied by default. `scripts/nx_budget.py` reserves the estimated ceiling in the office journal database before any provider call, settles with provider-reported usage when present, and settles unknown outcomes at the reservation — never at zero and never blindly retried. Console config and MCP status report caps and spend today from the same ledger. Prices are operator-configured estimates, not provider billing truth; reconcile against provider invoices. Remaining NX12: model routing policy, per-project/task caps, and invoice reconciliation.

## D28 — 2026-12-20

Administration via reviewed proposals (NX14): expert/skill registry changes are proposals (`scripts/nx_admin.py`), never direct dashboard/MCP edits. A proposal is validated against registry rules (registered skill references, semver bump on change, no-op rejection, secret-pattern rejection, active skill requires its SKILL.md, experimental promotion requires an owner approval reference), fingerprinted against a pinned base revision for idempotency, previewed as a diff, and applied only on a clean feature branch for reviewed PR merge with owner approval. No direct main write and no arbitrary file paths. Remaining NX14: console proposal UI, GitHub App PR creation, scoped rollout and rollback automation.

## D29 — 2026-12-20

Virtual office liveness (NX15): the office view now shows an accessible recent-events log (aria-live) fed by the authenticated SSE stream, a stale indicator when the stream is disconnected or silent beyond 45 seconds, per-expert overdue badges for tasks open over a day, and full reduced-motion handling (transitions, animations and hover transforms disabled). Presence remains derived from journal records only; no invented activity or percentages. Remaining NX15: richer scene/animation under the design system and per-event deep links.

## D30 — 2026-12-20

Blind expert evaluations (NX16): `scripts/nx_eval.py` issues calibration assignments from each expert's registered scenario/criterion without provider identity in the brief, hashes outputs instead of storing them, enforces reviewer/provider separation, and aggregates first-pass rate, rework and evidence coverage per expert/provider in a private ledger outside Core. Small samples are calibration evidence, not provider rankings. Remaining NX16: scheduled blind rounds across providers (NX09), regression comparison between registry versions, and console reporting.

## D31 — 2026-12-20

Design-system verification (NX17): deterministic tests (`tests/test_design_system.py`) now guard the console against the design standard — Arabic RTL shells with responsive viewport, Tajawal-first stack, visible focus, reduced motion including hover transforms, narrow-width layout, WCAG AA contrast (≥4.5) for the core text/background pairs in use, accessible live regions/labels/alerts, keyboard dialog dismissal, and no emoji as icons. Remaining NX17: browser-based keyboard/screen-reader/zoom passes, English LTR story, native mobile checks and asset/license inventory.

## D32 — 2026-12-20

Compliance expiry reminders (NX18): obligations live in a private JSON file outside Core; `scripts/nx_compliance.py` validates them (registered owner role, opaque evidence reference, reminder windows), reports overdue/due-now/due-soon, and records idempotent reminder tasks in the shared office journal. Expiry tracking is not regulatory acceptance, applicability or approval; those remain with the specialist, authorized representative and authority. Remaining NX18: source monitoring automation, applicability evidence per service, and console compliance view.

## D33 — 2026-12-20

Operations rehearsal (NX21): `scripts/nx_backup.py` performs online SQLite backup of the office journal with integrity checks and 0600 permissions, restores only to isolated paths (never overwriting a live journal or existing backup), and rehearses backup→restore with journal row/hash equality and measured duration. Production cutover, staging/production separation and rollback of deployed images remain owner operations on Coolify. Remaining NX21: scheduled backups with retention, write-freeze and callback-replay rehearsals, measured recovery objectives.

## D34 — 2026-12-20

Documentation validation (NX24): `scripts/nx_docs.py` guards the handoff contract in CI — entry points exist and cross-reference START_HERE, every internal Markdown link resolves, the decision register is contiguous, and the release queue covers NX01–NX25 with owners and acceptance tests. Remaining NX24: API contract/Postman validation for product kits and fresh-session handoff exercises per provider (with NX09).

## D35 — 2026-12-20

Owner direction confirmed: finish the dashboard as the operating surface first — a settings page linking every project repository and MCP — then onboard IBP as the first live trial of developing through the system, then the remaining projects. Implemented: persistent console project registry (SQLite `projects` table merged over `NX_PROJECTS` env entries, source-labelled), owner-authenticated `/api/projects` add/remove with repo-link validation, settings UI with project linking form, MCP client configuration snippet and budget display. Linking remains identity/navigation plus scan/development preparation; code scanning still needs a trusted read-only checkout on the server, and project development proceeds by branch and reviewed PR. Next: deploy, link IBP in settings, onboard `nx-ibp` (preview/apply/check, project context from real evidence), and run the first development task through the system.

## D36 — 2026-12-20

Interactive operations office (NX15), developed through the system's own office workflow (product-manager/creative-director → ui-ux/enterprise-ux → design-system/motion → frontend → documentation → design/qa/code review): authenticated `/api/experts` aggregates per-expert performance from the journal only (tasks by state, done/open/overdue, events, projects, work modes, last activity, average cycle time, presence working/review/blocked/assigned/idle, current task). The console shows an office pulse on the overview, animated presence on expert desks (reduced-motion safe, text equivalent for every state), performance bars on expert cards, and a per-expert record with activity history and task assignment control. No simulated activity: an expert with no journal record shows as available with no performance claim. Remaining NX15: per-event deep links and richer scene assets under the design system.

## D37 — 2026-12-20

Expert orchestration pipeline: the owner requests a service, the system assigns experts by task type. `orchestrate` mode (console + MCP `nx_orchestrate`, write scope) turns a request into staged expert tasks from the team plan for the project profile/flow; every expert is briefed with project, repo, constitution/context reading duty and selected skills. Stage 1 opens immediately, later stages wait and open automatically when the previous stage completes; the console shows live pipelines in the operations room and inside each task, with animated stage states. Stage execution remains branch+PR by the assigned expert's provider/agent, recorded in the journal; no stage approves or deploys itself. This implements the agreed vision: experts who know the repo, automatic assignment per task need, advanced animated office with per-agent profile/record, MCP control.

## D38 — 2026-12-20

Design pass applying the registered design sources to the console: command palette (dip/cmdk guidance: search experts, tasks, projects, sections; Ctrl/Cmd+K, visible trigger), transient toast confirmations with persistent errors kept in place (emilkowalski/sonner guidance), KPI/card shadow and hover polish (tremorlabs/tremor guidance, no second component system), semantic design tokens, dialog/toast motion with reduced-motion equivalents (motiondivision/motion guidance), spacing/edge/hierarchy second pass (jakubkrehel/make-interfaces-feel-better guidance). Already applied earlier: Tajawal/RTL hierarchy (anthropics/skills frontend-design adaptation), one icon family, focus/contrast/reduced-motion tests. Not adopted into the bundle by design: shadcn/radix/tailwind/mantine/daisyui component systems (guidance: own copied code, avoid competing token systems; evaluate per product), decorative marketing motion in operational views.

## D39 — 2026-12-20

HTTP MCP control endpoint on the console (`POST /mcp`, JSON-RPC, bearer `NX_MCP_TOKEN` ≥32 chars, constant-time compare, 401 otherwise): tools/list, nx_status, nx_tasks, nx_orchestrate, nx_task_create, nx_task_transition — the same journal the dashboard shows, so an external agent controls the live system and the owner watches it move. Expert profile redesigned: desk avatar, presence, always-visible performance grid (done/in-progress/events/overdue/cycle/projects), completion bar, work modes, current+done tasks, event history, collapsible instructions. Static assets are content-hash versioned at build time so redeploys bust browser caches deterministically.

## D40 — 2026-12-20

Named MCP provider registry in console settings: owner generates a token per provider/port (Muse, Codex, Claude, …) with read or read+write scope, shown once with a ready MCP client config (endpoint + bearer header); only the SHA-256 hash is stored, last-used is tracked, revocation is immediate, and read-only tokens are denied write tools server-side. Multiple providers connect to the same live journal concurrently. First provider to connect: Muse, to continue building the system through its own MCP.

## D41 — 2026-12-20

Information architecture correction (owner): projects are a primary surface, not a settings section. New «مشاريعنا» page in main navigation (second item): every NX project as a card with profile, repo link, scan mode, task/pipeline progress, and direct actions (request service from expert team, project tasks, repo scan, unlink), plus the link-project form. Settings now contains only system/MCP concerns: named MCP providers/tokens, budgets, AI review providers. Full console audit against the quality gate: request service, office, tasks, experts, roadmap, knowledge, events, projects, settings/MCP all reachable from persistent navigation or visible primary actions; command palette covers search across all of them.

## D42 — 2026-12-20

Owner direction: audit the code itself for the MCP connection failure, redeploy if needed, and adopt proven patterns from the nx-website repo admin (grouped workflow sidebar, settings with grouped sections incl. MCP/API tokens, pretitle breadcrumbs, KPI overview). Findings: MCP handler verified locally (tools/list 200, unauthenticated 401); live GET intermittent and POST consistently dropped from the agent egress while the dashboard works for the owner — consistent with HTTP/1.0 close semantics through the Coolify proxy. Fix: Handler protocol_version HTTP/1.1 with explicit Connection: close. UI: sidebar grouped المنظومة/العمليات/المعرفة والإطلاق with pretitle breadcrumb per page, following nx-website admin architecture. Owner redeploy required, then retest MCP live.

## D43 — 2026-12-20

Owner direction: reuse the NX Admin Hub design system from nx-website (backend/src/admin) to save time and effort. Applied its brand layer verbatim in tokens and behavior: navy gradient sidebar (#0B2545→#0E2B50, 264px), grouped nav headings, active item indicator bar, canvas #F4F6FA, line #E6EAF0, ink/muted scale, brand blues (#144272/#205295/#2C74B3), card radius 14px with Admin Hub elevation/hover, 10px controls, Tajawal stack, status colors (ok/warn/bad). Tabler itself not vendored: the console already has its component layer; tokens and patterns are the shared system. Redeploy required to see D41–D43 and retest MCP after the HTTP/1.1 fix.

## D44 — 2026-12-20

Page UX per NX Admin Hub methodology (owner clarification: page opening/layout experience, not platform mechanics): hash-routed pages (#/overview, #/projects, #/office, #/tasks, #/experts, #/roadmap, #/knowledge, #/events) so refresh, deep links and back/forward land on the same page; scroll position saved per history entry and restored on back/forward, new page opens at top (Admin Hub route() behavior); each page carries pretitle breadcrumb, title and one-line intro; page fade-in on navigation with reduced-motion respect.

## D45 — 2026-12-20

Owner: side pages must open; redesign pages structurally, not only restyle. Navigation hardened: go() sets state first, then location.hash (hashchange drives back/forward/refresh), scroll to top; removed main remount key. Page composition rebuilt to Admin Hub structure: page-head card (pretitle/title/intro/tools), card sections with header bars, KPI stat cards, action cards, consistent 1rem rhythm and content width.

## D46 — 2026-12-20

MCP GET fallback: POST from the agent egress is dropped before response while GET reaches intermittently (dashboard and code verified). `GET /mcp?method=tools/list|tools/call&name=<tool>&args=<base64url-json>` runs the identical bearer authorization, scope enforcement and tool handlers as POST /mcp. No new token needed; the stored provider token works on both transports. Client helper retries GET until the intermittent path answers.

## D47 — 2026-12-20

Root cause of MCP 401s: generated provider tokens disappeared from settings after redeploy (owner screenshot: no providers), so the journal/provider DB was not persisting. Dockerfile now declares VOLUME /data so Coolify keeps a persistent volume across redeploys; /health reports mcp_providers and journal counts so persistence is verifiable without login. Owner must redeploy once, generate the Muse token again, and confirm the provider remains listed after a further redeploy.

## D48 — 2026-12-20

MCP nx_project_link tool: write-scoped providers link project repos to the system through MCP (same save_project validation as the dashboard), so the connected agent onboards projects itself. Verified live after D47: Muse NX provider connected read+write, tools/list and nx_status answered from the deployed console.

## D49 — 2026-12-20

Owner: settings must be a full page, not a popup; all pages to best standards using NX Admin Hub tables/counters/elements, developed by the platform experts per project instructions. Settings is now page #/settings in the النظام nav group: connected-connectors table (name, scope, created, last used, live status, revoke), add-connector form for new providers, token shown once with ready client config, budgets, AI review providers, and step-by-step linking instructions (endpoint, bearer header, POST/GET transports, tool list, verification, revocation). Admin Hub table system applied (header row, hover, status pills, tabular numerals for counters/tables).

## D50 — 2026-12-20

All pages rebuilt to NX Admin Hub composition by expert role (UI/UX: page structure and intros; Enterprise UX: settings/connectors and instructions; Design System: tables, counters, status pills, tabular numerals; Frontend: hash routing, scroll restore, build/CI verification): overview KPI + actions + office pulse; projects KPI + cards + linking; office pipelines + presence; tasks KPI + table; experts KPI + performance cards; roadmap KPI + table; knowledge KPI + table; events table; settings connectors table + add provider + instructions. One owner deploy after this batch; no intermediate deploys.

## D51 — 2026-12-20

Owner: analyze NX Admin Hub and have design/platform experts apply it in detail; automation per project instructions and original build conversation; virtual employees visible in an interactive dashboard. docs/ADMIN_HUB_ANALYSIS.md records the analysis and expert application map. Interactive office floor: employee cards with animated desks, presence states, speech bubbles from journal current task, performance bars, profile modal; KPI accent bars, filter toolbar card, badge pills. Persistence lesson recorded: Coolify anonymous volumes do not survive redeploy; named volume on /data required (owner added it 2026-12-20).

## D52 — 2026-12-20

Owner sequencing: project linking last; complete all remaining gaps, then one deploy. GitHub webhook intake (NX07): POST /webhooks/github, HMAC-SHA256 verified with NX_GITHUB_WEBHOOK_SECRET (503 unset, 401 bad signature), PR and CI events recorded into the journal with idempotent replay keys, visible in office feed and events page. Remaining owner-gated items stay explicit: provider keys + budgets before any provider dispatch, project checkouts on server for scan mode, NX09 clean provider sessions, remaining repo access for onboarding.

## D53 — 2026-12-20

Owner correction, binding: experts run through MCP providers only (Muse now; Codex/Claude later with their own named tokens from console settings). Do not ask the owner for AI provider API keys or provider budgets; the optional API-key review path in code is not the platform design and must not be presented as a remaining requirement. This supersedes the "provider keys + budgets" wording in D52's remaining-items list. Binding rule restated by the owner the same day: take no decision except by returning to the project instructions and adhering to them exactly; do not invent from one's own head. Before any step, re-read the owner's instructions in conversation, AGENTS.md, START_HERE, PROJECT_RECORD, CONTINUITY, RELEASE_QUEUE and LAUNCH; if a proposal conflicts with them, stop and surface the conflict instead of executing it.

## D54 — 2026-12-20

Owner question: do UI/UX experts have the repos given to them, and was the NX Admin Hub design registered in the system per project instructions? Design sources registry already held 45 sources assigned by expert role (registry/design-sources.json). Gap found: nx-website Admin Hub was analyzed in docs/ADMIN_HUB_ANALYSIS.md but not registered as a design source. Registered it (46th source) for ui-ux-designer, enterprise-ux, design-system-engineer, motion-designer, frontend-engineer and design-reviewer with guidance pointing to the analysis doc.

## D55 — 2026-12-20

Owner: instead of only analyzing Admin Hub, quote its code itself and apply it to console design/elements; future projects likewise from any NX GitHub repo experts can access; a named component from any platform may be taken as-is and worked on. Recorded in docs/CODE_REUSE.md with license, attribution, adaptation and secret-exclusion rules.

## D56 — 2026-12-20

Owner clarification: quote Admin Hub design elements themselves (blog/social page design, content calendar, tables, buttons, dropdown lists, counters/KPIs) and apply them as design to this console. Applied quoted element styles: KPI cards (2.05rem tabular value, label, accent), dropdown select with chevron and focus ring, primary/secondary buttons, table header/even rows, badge pills, date inputs. Future named components from any NX repo may be taken as-is per docs/CODE_REUSE.md.

## D57 — 2026-12-20

Managed engineering services and live virtual office (ChatGPT update): service request classification, MCP claim/progress/finish with leases, continuous learning proposals, live office floor, Intelligent Design Resource Selection with design_policy snapshot and design_review evidence gate. AffectUI assigned to design roles. See docs/MANAGED_SERVICES.md.

## D58 — 2026-12-20

Owner: apply first on our console; use registered sources especially flohoeller/affectui (agent UI); agent monitoring screen like W17ant/Claude-Office and ajsahni/agents-office, improved as much as possible; register both in design-team sources; Intelligent selection applies to all experts in every agent project (best methods/practices intelligently from sources and expertise). Registered both office sources (48 total), documented all-expert intelligent selection, enhanced live activity monitoring styles with reduced-motion respect.

## D59 — 2026-12-20

Owner emphasis: the three repos must actually be applied, not only referenced. Inspected W17ant/Claude-Office (MIT), ajsahni/agents-office (PolyForm Noncommercial + Sahni.ai terms — patterns only, no code copied), flohoeller/affectui (MIT). Applied in console office screen as original NX implementation: Claude-Office whiteboard task columns (ready/running/done), needs-you blocked banner, per-executor session pills, click-to-inspect seats; agents-office department pods/rooms with task-status panel and LIVE strip; AffectUI one-line tool-call activity cards and thinking/working pill with reduced-motion respect. Presence/activity remain journal-derived; no simulated work, no Pro assets.

## D60 — 2026-12-20

Owner additions: apply design/monitoring also to مكتبة الوسائط / media-office profile, and redesign overview cards «آخر العملاء المحتملين» and «آخر الصفحات». Added overview cards in Admin Hub composition with AffectUI tool-call rows: latest leads derived only from journal service requests (honest empty state + next action, no invented leads), latest pages from linked projects/repos with task counts, and a media-office card covering the registered media-office profile (media + internal-operations) with journal tasks or honest empty state and linking next action. Monitoring/AffectUI patterns cover media-office like every project.

## D61 — 2026-12-20

Owner: design is great but colors must follow NX identity. NX brand tokens from Admin Hub are now dominant across office/monitoring/media/overview cards: navy #0B2545/#0E2B50, blues #144272/#205295/#2C74B3, canvas #F4F6FA, line #E6EAF0, Tajawal; room accents muted subordinate blues; status colors retained only for state meaning.

## D62 — 2026-12-20

Owner correction: «آخر العملاء المحتملين», «آخر الصفحات» and media-office cards do not belong on this console's overview (they are Admin Hub concepts), and the agent monitoring screen was not findable. Removed those three cards from overview; office surface renamed «مراقبة الوكلاء» in navigation and overview entry points. Monitoring remains journal-derived with rooms/desks/presence/live activity.

## D63 — 2026-12-20

Owner: bold creative redesign of ALL console pages using flohoeller/affectui, W17ant/Claude-Office and ajsahni/agents-office, intelligently (Intelligent Design Resource Selection). Implemented as an original NX visual system layer across overview, agent monitoring, tasks, experts, roadmap, knowledge, events, projects and settings: navy gradient page headers with LIVE journal indicator, gradient KPI numerals, elevated 18px cards, AffectUI activity/toolcall rows and thinking pill, Claude-Office whiteboard/needs-you/session pills, agents-office department pods and LIVE strip (patterns only; PolyForm Noncommercial, no code copied), NX identity colors dominant, motion with reduced-motion respect, journal-derived activity only, no other-project cards. Executed via managed service request bold-redesign-d63-20261220 with design_review evidence.

## D64 — 2026-12-20

Owner console UX request executed via managed service: dispatch banner no longer implies MCP setup is missing (connectors healthy; execution starts when an executor session claims; setup button only when no write connector exists); expert detail is a full page `#/expert/<id>` with back navigation, hero, performance, detailed tasks with notes/evidence, event/step history, design sources and expert guide/control; brand renamed «منصة خبراء NX»; optional interactive sounds (off by default, owner toggle, persisted) with toast notifications; waiting/idle agent and task clarity polish; NX identity and journal-derived activity only, reduced-motion respected.

## D65 — 2026-12-20

Owner complaints directed via technical-lead to UI/UX and related experts: button text invisible (same color as button), expert hero title dark on dark, professional design standards from sources/repos not applied, tables/cards not elegant enough, pipeline interactivity/motion/animation missing; develop expert instructions if they limit quality. Fixes: forced primary-button white-on-brand contrast, hero/header white text, elegant gradient-header tables and elevated cards, interactive animated pipeline stages with reduced-motion respect, contrast/verification gate added to design expert roles. Managed request design-contrast-d65-20261220-1.

## D66 — 2026-12-20

Owner: apply the root solution via experts so outputs improve in any project; bold redesign of ALL dashboard pages per registered sources (flohoeller/affectui, W17ant/Claude-Office, ajsahni/agents-office patterns only, design registry), not CSS layers only. Implemented: auto-carried acceptance standards in every service-request brief (owner one sentence); visual acceptance gate before closing design stages (before/after, selector usage, deployed artifact); independent-reviewer separation in acceptance checks and expert roles (Arabic translations bound); structural command band + live metrics + sidebar live-activity ticker on every page (overview, monitoring, tasks, experts, expert detail, roadmap, knowledge, events, projects, settings), office live activity throughout execution until merge, NX identity dominant, journal-derived only, reduced-motion respected. Managed request root-solution-d66-20261220-1.

## D67 — 2026-12-20

Owner: fix the rules and the issue radically; handle experts and their instructions per best standards guaranteeing high-precision outputs for all experts, with evidence (command band light text on white, white buttons with invisible text in expert hero, vertical broken text in service-request modal; globals.css 585 lines, 15 design changes D58-D66, 14 !important). Root causes found in code: generic `main.page>section` white-background rule overrode `.command-band` (higher specificity), hero buttons inherited white text onto white button backgrounds, and the command band was also rendered inside the modal article squeezing its 5 metric columns. Fixes: D65/D66 appended layers replaced by one consolidated D67 design-system layer in globals.css with zero !important, every button variant declares background+foreground together, dark surfaces explicit, modal width min(760px,100%) RTL-safe with no page chrome (command band removed from modal), metrics minmax(96px,1fr). Automated gates: tests/test_design_system.py fails on !important, generic surface override, modal command band, contrast pairs below WCAG AA, or missing expert gate; browser acceptance asserts computed contrast of hero/command/header buttons. All 21 expert roles, the global operating policy (EN/AR), Arabic guides (hash-bound) and acceptance evidence (`measurable-precision` check for every expert) now carry the D67 measurable precision gate. Managed request design-system-d67-20261220-1.

## D68 — 2026-12-20

Owner: «لا عاد تستخدم عناصر Admin Hub احس هي اللي دمرت المعايير» then «اطلب منهم الان اعادة التصميم وفق المصادر المسجله للفريق». Bold redesign of ALL dashboard pages per registered design-team sources only (flohoeller/affectui priority, MIT free components; W17ant/Claude-Office MIT; ajsahni/agents-office patterns only, PolyForm Noncommercial, no code copied; registry candidates via Intelligent Design Resource Selection), NX identity dominant. Removed Admin Hub-derived layers from console/app/globals.css (D43 tokens/sidebar, D49/D55/D56 quoted KPI/buttons/dropdowns/tables/calendar, copied KPI blob and --tblr token) and replaced them with a registered-sources system: glass department-pod nav, AffectUI activity/status surfaces and tool-call cards, Claude-Office whiteboard/needs-you/session pills, agents-office LIVE-strip patterns, solid KPI numerals, sticky table heads, 44px fields/buttons/inputs with visible focus. Registry source wa1eeed/nx-website (NX Admin Hub) set to status hold with owner-ban guidance, so design_policy candidates exclude it. D67 gates retained: zero !important, WCAG AA contrast pairs, computed-contrast browser gate, visual acceptance, measurable precision. Managed request redesign-registered-d68-20261220-1.

## D69 — 2026-12-20

Owner: knowledge approval card stays after approval, some proposals have no approve button, design does not match AffectUI, standards still failing; approve ALL knowledge proposals and radically develop the dashboard. Root causes in code: knowledge tab rendered every learning item in one list regardless of status (decided cards never left), legacy proposals recorded before plain fields had learningComplete=false so the modal approve button was disabled/absent in practice, and nx_learning MCP was read-only so owner-directed approval could not be executed by the executor. Fixes: pending Decision Inbox (AffectUI pattern: open decisions, two quick answers) shows only proposed items with plain what/why/where/acceptance-effect/evidence/source and direct approve/reject on the card plus approve-all; optimistic local status flip removes the card immediately, decided items move to a collapsed history; server learning_plain backfills legacy proposals only from their own summary/source/scope so none is unapprovable, and new proposals are stored plain-complete; new write-scoped POST-only MCP nx_learning_review (single id or all=true) executes owner-directed approval, approval still only permits a reviewed central PR. Dashboard AffectUI match: calm white surfaces, hairline borders/soft shadows, decision cards with staggered reveal, tool-call one-line rows, session pills, Thinking Loader pill retained, reduced-motion respected, NX navy/blue/Tajawal dominant, held Admin Hub source still excluded, D67/D68 gates retained (zero !important rules, WCAG AA pairs, automated fail-on-break tests). Managed request knowledge-affectui-d69-20261220-1. Live approval of the 11 proposed items (7 already accepted-for-pr) executes via nx_learning_review all=true immediately after owner deploy of this decision, since the live console does not yet expose the tool.

## D70 — 2026-12-20

Owner approved full frontend rebuild with ACTUAL AffectUI components, not CSS imitation («التغيرات طفيفه...» then «نعم»), and directed expert instructions to avoid the root problem radically and never repeat it: no CSS-layer imitation when a component rebuild is required, measurable visual acceptance before merge. Vendored actual free MIT AffectUI components at upstream revision e38ca818aefe5defe8aa6a464e2e84dd7884f3a8 (button, card, badge, avatar, decision-inbox, tool-call-card, text-field, empty-state, progress-tracker, segmented-control, separator, spinner, thinking-loader, number-ticker; license + provenance in console/app/vendor/affectui; no Pro) and integrated them across all pages: header/request/approve-all Buttons, overview Card, state Badges, expert Avatars (agent kind, journal-derived working), knowledge DecisionInbox (server-authoritative onDecide, plain explanation retained, card leaves pending), office ToolCallCards, search TextField, guide-language SegmentedControl, pipeline ProgressTracker, command/KPI NumberTickers, EmptyStates. Shell styles replaced in place (white AffectUI header/command surfaces, hairline borders, light table heads, NX navy sidebar/identity) — no new override layer. D70 no-imitation gate added to all 21 expert roles, Arabic guides (hash-bound) and operating policy EN/AR: component rebuild required => actual licensed components with provenance, styles replaced in place, measurable visual acceptance before merge (rendered before/after, component-usage proof, WCAG AA, RTL 390px/desktop, zero !important, fail-on-break tests); slight/broken redesign output is a system defect requiring rule+gate fix. Knowledge approve-all executed live via nx_learning_review (12 accepted-for-pr) before this change. Managed request affectui-rebuild-d70-20261220-1.

Owner follow-ups (D70): Enterprise UX (NX/16), Senior Frontend (NX/06) and Motion (NX/19) must work on design/frontend/motion tasks — routing additions and enterprise/office/landing/mobile workflows now assign all three explicitly even when release/deploy is primary, with a routing test. Live activity bar shows every working expert step-by-step with latest nx_work_progress note and age; instructions require progress at every step and at least every few minutes. Design sources added by owner: navbar.gallery, styles.refero.design, cta.gallery, landingfolio.com, reactbits.dev, affectui.com (expanded) with license caution and design-expert assignment; scrolltide.co excluded/deleted because some prompts require paid license — only free/license-clear sources registered.

## D71 — 2026-12-20

Owner added large design skills/sources lists and directed: add the skills and sources, delete the broken and the paid. Registry `registry/design-sources.json` deduplicated against the 53 existing sources (AffectUI, shadcn/ui, Radix, Tailwind, Motion, Magic UI, Sonner, Recharts, Storybook, Impeccable, Taste Skill, Emil Kowalski skills, Vercel guidelines, Uizze, Anthropic frontend-design, React Bits, inspora, 60fps, land-book, saaspo, footer.design, bencho, cta.gallery already registered) and expanded to 85 sources assigned to design experts (ui-ux, enterprise-ux, design-system, design-reviewer, frontend, motion, landing, creative-director). Added: transitions.dev, orbui.dev, awesmos.com, originkit.dev, beui.dev, libraries.dev, motion-primitives.com, cult-ui.com, animate-ui.com, ui.aceternity.com, 21st.dev, scrollshaders.com, nextlevelbuilder/ui-ux-pro-max-skill, vercel-labs/agent-skills, tt-a1i/archify, cathrynlavery/diagram-design, Nutlope/hallmark, JCodesMore/ai-website-cloner-template (own/licensed sites only), zarazhangrui/frontend-slides, jakubkrehel/skills, oso95/scroll-world, google-labs-code/stitch-skills, benjitaylor/skills, penpot/penpot, lucide-icons/lucide, floating-ui/floating-ui, clauderic/dnd-kit, microsoft/playwright, landddding.com, fontinlogo.com, on.design, recent.design, backgrounds.supply, posts.design. Free/license-clear only: freemium libraries registered for their free/MIT tier with paid/Pro/premium explicitly excluded in guidance. Deleted/not registered as paid-license or premium: scrolltide.co (stays deleted, paid prompts), horizonx.so and boardui.com (removed from registry, premium kits/templates), mobbin.com (paid subscription), logotouse.com (premium logos), modulify.ai and its templates (paid tool), motionin.design, iconly.design (premium icons), wonderlist.design, paperanimation.ai. Truncated GitHub names in the owner lists resolved to their real repositories (ui-ux-pro-max-skill, diagram-design, hallmark, ai-website-cloner-template, frontend-slides, scroll-world, stitch-skills, benjitaylor/skills); unresolvable duplicates dropped. Test `test_d71_owner_sources_free_only` fails if a banned paid source returns or duplicates appear. Admin Hub remains held/banned. Managed request design-sources-d71-20261220-1.

Owner follow-up (D71): after registration, team redesigns the dashboard applying best standards, choosing the best sources/skills they have — qualitative radical leap, exceptional creative work, no slight edits. Applied in the same change: D68/D69 style blocks replaced in place (not stacked) by one D71 command-center system chosen from the registered sources — AffectUI actual components retained (DecisionInbox/ToolCallCard/ThinkingLoader/NumberTicker), Claude-Office whiteboard/needs-you/session pills, agents-office pods/LIVE patterns only, transitions.dev free-core + motion-primitives/beUI motion craft, UI UX Pro Max/Taste Skill/Impeccable critique, Vercel guidelines, Emil motion. Every page now opens with a navy-gradient header (white 2.15rem title, glass tools) and a dark navy command band with glass live metrics; gradient sidebar with gradient selected nav; bento cards/KPIs with top accent, 2.2rem numerals and lift hover; navy sticky table heads; staggered reveals; reduced-motion respected; WCAG AA explicit foregrounds; zero !important; Admin Hub still banned/held. Visual acceptance: local console build succeeds (app.css 71.8kb) and computed-contrast browser gate in CI must pass before merge.

## D72 — 2026-12-20

Owner strict commitments after repeated design failures: assign the task to the team, team distributes precisely, owner sees who works on what, never ignore any required member, in all projects henceforth; record all promises in platform instructions for any MCP connector so none repeats the violations. Implemented: `required_experts()` in `scripts/nx_service.py` derives required specialists from primary flow + every secondary matched flow + explicit task signals (motion/animation, frontend, dashboard/design, security, database, deploy/release, MCP, mobile, landing); `combine_stages(..., text)` inserts every missing required expert into the pipeline (no silent omission), office passes title+brief, full roster visible as pipeline tasks from creation. Test `D72RoutingCompleteness` fails if any signal-required expert is unassigned. AUTO_STANDARDS, acceptance check `strict-commitments`, all 21 role instructions, Arabic guides (hash-bound) and operating policy EN/AR record: precise visible assignment, progress at every step, no completion/redesign claim before deployed visual evidence the owner can see, measurable acceptance + reference screenshots before design work, central-repo instructions literally, explicit capability limits before promises, fix breakages before new redesign cycles. Owner also rejects navy insistence: navy-dominant design removed in place — light AffectUI-style surfaces (white header/sidebar/command band/hero, hairline borders), NX blue (#205295/#2C74B3) accent only, no navy headers/sidebar/command bar/hero; recorded as "no navy dominance" in AUTO_STANDARDS, roles and policy, with fail-on-return CSS tests. Managed request strict-commitments-d72-20261220-1.

## D73 — 2026-12-20

Owner-approved strict path, ONE pilot page: مراقبة الوكلاء (agent monitoring), not overview and not all pages. Actual AffectUI MIT components (e38ca818) rendered in `officeSurface` (Button/Card/Badge/NumberTicker/ProgressTracker/EmptyState) with `data-source-evidence` in code; light surfaces, NX blue accent only, no navy dominance (office-head navy gradient overridden in pilot scope), 44px targets, AA contrast, reduced-motion. Enforcement test `test_d73_office_pilot_source_evidence_and_enforcement` fails merge without source-application evidence in the office surface, with navy pilot surfaces, or with sub-AA pilot text. No completion claim before owner sees deployed pilot after one deploy; generalization only after owner acceptance. Managed request office-pilot-d73-20261220-1.

## D74 — 2026-12-20

Owner added three agent-UI libraries for the team and directed applying what can be applied. License check (free only): agents-ui/agents-kit is Non-Commercial License (commercial use prohibited without written permission) — registered `hold`, reference only, no code/components applied to NX commercial console. codesweep-ai/ui is Apache-2.0 — registered pilot and applied as adapted AgentStatus/PulseBadge strip in `officeSurface` with `data-applied-source` evidence. vivek100/AgenticGenUI is MIT — registered pilot and applied as adapted Timeline/ChecklistWithProgress for the chosen pipeline in `officeSurface`, no CopilotKit dependency. Registry 85→88 sources. Light surfaces, NX blue accent only, no navy dominance, 44px targets, AA text, reduced-motion inherited from pilot scope. Test `test_d74_agent_sources_registered_and_applied` enforces hold/license/evidence and that agents-kit code never enters the office surface. No live-success claim before owner deploy and visual acceptance of مراقبة الوكلاء. Managed request agent-sources-d74-20261220-1.

## D75 — 2026-12-20

Owner directed a deep visual audit of every page, finding errors ourselves, then directing the team each by specialty for comprehensive development, using registered sources/libraries optimally with evidence. Local-build screenshots (1440x1000) of all nine pages plus expert page found concrete errors: command-band/office NumberTicker rendered missing-glyph diamonds instead of numbers (ar-locale Arabic-Indic digits unrecognised by split()); live-ticker small text pale/illegible; header tool buttons wrapped narrowly; Knowledge/Office EmptyState icon giant (1064px) and expert avatars blank because console CSP (`default-src 'self'`, no unsafe-inline) blocks vendored AffectUI components' injected `<style>` elements; settings pretitle wrong group; oversized empty search bars; small targets. Root fix without weakening CSP: `console/vps/build.sh` extracts each vendored component's css template into served `public/app.css`; NumberTicker defaults to en-US western digits; D75 CSS layer fixes ticker contrast, nowrap 44px header tools, compact command band, avatar/presence, expert hero art, perf wrap, action grid, checkbox/link targets. Managed request visual-audit-d75-20261220-1. No live-success claim before owner deploy and visual acceptance.

## D76 — 2026-12-20

Owner dashboard request: redevelop the platform, its elements and pages per https://github.com/shadcn-ui/ui. Applied actual shadcn/ui component APIs/variants (MIT, owned copied code in `console/app/vendor/shadcn/ui.tsx` with LICENSE/PROVENANCE): Button variants/sizes, Badge, Card family, Input, Separator, Skeleton, Alert family, Table family with upstream `data-slot` conventions, adapted to NX plain-CSS tokens (no Tailwind runtime/CDN, CSP preserved, no new dependency). Integrated across all pages via shell header (shadcn Button/Badge), tables (`ui-table`), forms/inputs/selects, cards/sections and primary actions in the D76 globals section; `data-applied-source="shadcn-ui/ui"` on main. Light surfaces, NX blue #205295/#2C74B3 accent only, no navy dominance, 44px targets, AA pairs, reduced-motion. AffectUI agent-specific components retained. Enforcement test `test_d76_shadcn_redevelopment_evidence`. No live-success claim before owner deploy and visual acceptance.

## D77 — 2026-12-21 — execution independence and quality enforcement

Owner authorized a temporary appearance freeze and engineering repair following repeated
wrong-surface changes and self-review. Implemented strict versioned execution,
parallel advisory work, serialized writes, same-candidate independent review,
authenticated CI/PR and visual gates, bounded rework, measured learning approval and
private worker pilot configuration. See [Quality engine](QUALITY_ENGINE.md) for
the operational contract, migration, scope, known gaps and release prerequisites.
No claim of real provider execution or design competence until demonstrated.

D77 staging activation follow-up: added a configuration-only worker preflight, strict-only claim filter and persistent documentation pilot unit. Owner deploys an isolated staging resource and authorizes dedicated workers; no production deployment or provider login performed. See docs/STAGING_PILOT.md.

### D78 — Continuous evaluation on existing projects (2026-12-21, owner approved)

Supersedes D77 standalone staging/pilot release prerequisite: no new repository,
second office deployment or synthetic task required. Use existing authorized
projects and evaluate outcomes during genuine requests. Retain all quality gates,
least privilege, project isolation, and owner deployment. One explicit project per
native worker, even when strict enforcement spans multiple projects. [Activation
runbook](STAGING_PILOT.md) and updated preflight tests implement this decision.
Live provider performance is evidence to collect during normal operations.

### D79 — Scoped native engineering execution (2026-12-21)

Extend the existing subscription adapter, not model API billing. Owner-authorized
source/test directory roots and an explicit nonvisual workflow allowlist are
required; documentation remains the default. Native workers select multiple
approved workflows without claiming unrelated tasks. Code changes are isolated
to a managed branch and draft PR. Review claims wait for authenticated receipts
on the exact candidate; Claude reads the actual diff and CI job/step conclusions.
No deployment, protected configuration edits, arbitrary dependency changes,
cross-repository reuse or visual claims. A clean matching Core checkout and
deployed revision are required before polling; stop on revision drift.
No live account, real product write, or empirical agent competency verified.
See [native activation](STAGING_PILOT.md) and [runtime](EXECUTOR_RUNTIME.md).
