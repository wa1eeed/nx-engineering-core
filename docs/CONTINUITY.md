# Engineering handoff log

The [launch matrix](LAUNCH.md) owns milestones. [Start here](START_HERE.md) owns onboarding. Use this log for dated checkpoints and handoffs. Record the real commit and CI run in the linked pull request. Append superseding decisions rather than rewriting history.

## 2026-12-20 — Required checks

- Baseline [PR 4](https://github.com/wa1eeed/nx-engineering-core/pull/4) added a private queue. One passing job previously satisfied the job-presence check. That did not establish coverage.
- Added a Core-specific inventory and a separate read-only workflow for main pushes. The CLI now requires an explicit policy and live refresh before a queue gate can clear. A legacy jobs export alone is insufficient.
- Added a deterministic worker to reproduce one assigned content observation without dispatching a model. Run [the documented exercise](CHECK_INVENTORY.md) before changing it. Test wrong revisions, skipped checks, replay, missing evidence and stale assignments.
- Verify the first inventory run on GitHub after merging. PR validation alone cannot establish that a post-merge workflow executed. Confirm repository and event scope before adapting to any product.
- Remaining: private authenticated identities, durable multi-device storage, sandboxing, signed or otherwise authenticated provider results, independent review, provider trials, recovery exercises and owner release approval. Keep sensitive follow-up inside the affected product.

## 2026-12-20 — Verified cloud checkpoint and response intake

[PR 5](https://github.com/wa1eeed/nx-engineering-core/pull/5) merged at e6e3ce2f96cbc1ec9e272bb084c37895b2bf6876. [Main checks](https://github.com/wa1eeed/nx-engineering-core/actions/runs/50579799986) passed. The [automatic observer](https://github.com/wa1eeed/nx-engineering-core/actions/runs/50579838413) reported installer attempt 1 on that revision, with deployment authorization false. This verifies one configured workflow in Core only.

The [queue protocol](QUEUE.md) now includes a blank return form and scope validation. The synthetic exercise includes a provider-shaped return, explicit separate review and reopening. It does not test native client conformance. Next run a clean session per provider with sanitized data, compare evidence and record actual tool versions. Before multi-user operation enforce authenticated identity, reviewer separation, expiry, revocation and secure private storage outside public Core. Continue to use the launch matrix for unresolved gates.

## 2026-12-20 — Private console pilot

Read [the 25-item queue](RELEASE_QUEUE.md) and [console handoff](../console/README.md). The private source revision, rebuild instructions, access boundary, verification and missing checks are recorded there. A successful deploy does not verify signed-in task persistence. Start with NX13, then NX09 and NX10. Keep the independent private security review open. No public repository contains operator records.

## Self-hosted transition — 2026-12-20

Follow [Coolify](COOLIFY.md). The root Dockerfile uses console/app/page.tsx and scripts/nx_office.py. Older D1 server code is excluded. Verify the CI image check and actual VPS login, volume, origin, event stream and recovery with synthetic data. The prior hosted demo is independent. Migration and retirement require separate confirmation. The review CLI and web journal remain separate. Next integrate authenticated worker packets, budgets, repository synchronization and isolated PR execution.

## 2026-12-20 — NX13 checkpoint: deployed-revision verification

- Baseline verified at f486742 (merge of PR 8, Coolify office): 64 Python unit tests passed, `node tests/events.cjs` passed, `python3 scripts/nx_rehearse.py` passed with deployment authorization still false, and `python3 scripts/nx_team.py ibp enterprise` emitted a plan-only result. Open PRs could not be listed from this session (no GitHub CLI authentication); reconcile them before merging.
- The owner dashboard on the company VPS (Coolify) was checked read-only on 2026-12-20: it redirects to the owner login page with no visible error. No credentials were entered. This proves reachability and the login gate only; it does not prove task persistence, event streaming, redeploy survival or recovery.
- Gap closed in code: `/health` previously returned only `{"ok": true}`, so the deployed revision required by the Coolify runbook could not be verified. It now reports `revision` (from the `NX_REVISION` build argument, validated as a Git hex id, otherwise `unknown`) and `version`. Unit tests cover valid, malformed and missing revisions; a local synthetic run (built UI, disposable SQLite) passed the full office smoke test — login, access denial, origin rejection, SSE, persistence, conflicts, plan, logout — and the journal survived a server restart with 6 rows. Docker was unavailable in that session, so the container build itself remains CI-verified only. Stale console notes (legacy hosted prototype, "dashboard not implemented") were corrected to the D23 self-hosted target.
- Remaining NX13 acceptance, owner-operated with synthetic data only: redeploy with the `NX_REVISION` build argument set to the reviewed commit, confirm `/health` reports that commit, sign in, create a synthetic task, watch it arrive in a second window via the event stream, redeploy again and confirm the task and history survive, then rehearse restore to an isolated volume. Record results here without credentials or customer data. Next after NX13: NX09 clean provider sessions, then NX10 authenticated dispatch.

## 2026-12-20 — D24: repository linking and operator MCP

- Owner direction recorded as D24: the dashboard links to the central repo and each project repo, MCP is configured for development/control, and documentation continuity is updated in the same change as every phase so another provider can resume from Git alone.
- Implemented on branch `feat/mcp-repo-linking` (stacked on `feat/nx13-deployed-revision`): shared linking model in `scripts/nx_office.py` config (`NX_CORE_REPO`, per-project `repo` validated as `owner/name`, console settings show central/project links and MCP scopes, project filter includes linked projects); `scripts/nx_mcp.py` stdio MCP server with read tools (`nx_status`, `nx_release_queue`, `nx_team_plan`, `nx_experts`, `nx_tasks`), handoff resources and `nx_continue` prompt; single write tool `nx_task_create` gated by `NX_MCP_SCOPES=write` with required idempotency key, deduplicated in the shared office journal so console and MCP see the same tasks. Audit lines (tool/decision/scopes, no payloads) go to stderr.
- Explicitly deferred, not absent: provider execution, scanning, code edits, PR creation, approvals/releases via MCP (need NX10/NX11/NX12 and per-action owner approval); delegated third-party MCP surface and HTTP authorization; GitHub write access via narrow GitHub App per repository.
- Verification: 70 Python tests passed (including MCP initialize/discovery, write denial without scope, idempotent write sharing the journal, unknown method/resource, repo-link validation rejecting path traversal), Node events and rehearsal passed, rebuilt UI passed the full office smoke test, and a live MCP `nx_status` call reported the linked central repo with a redacted audit line on stderr. Docker remains CI-verified only in this session.
- Next: NX13 owner acceptance on Coolify, NX09 clean provider sessions using the MCP handoff resources, then NX10 authenticated dispatch design. Branches are local until the owner approves pushing/opening PRs.

## 2026-12-20 — D25: authenticated dispatch first slice (NX10)

- Implemented on branch `feat/nx10-authenticated-dispatch` (stacked on `feat/mcp-repo-linking`): `scripts/nx_dispatch.py` issues HMAC-SHA256 assignment envelopes around queue packets (issuer, audience, 60s–7d expiry, single-use nonce), verifies them with revocation/replay state in a private SQLite file outside Core, and verifies provider-signed returns against the assignment nonce before queue intake, consuming the nonce. Secrets are environment-only, minimum 32 characters.
- Boundary kept: authentication covers the channel, not the findings. Returns stay unverified evidence; separate human acceptance still required; no envelope authorizes edits, approvals or deployment.
- Verification: 75 Python tests passed (dispatch denial cases: tamper, wrong audience, expiry, revocation, replay, wrong provider key, weak/missing secret), Node events and rehearsal passed.
- Remaining NX10: per-provider key provisioning/rotation, tenant/role binding, console intake wiring. Next in plan order: NX13 owner acceptance on Coolify (needs owner), NX09 clean provider sessions, NX11 sandboxed worker design.

## 2026-12-20 — D26: bounded worker runtime (NX11)

- Implemented on branch `feat/nx11-sandboxed-worker` (stacked on `feat/nx10-authenticated-dispatch`): envelope-gated subprocess worker with scrubbed environment, temp cwd, closed stdin, output cap, rlimits, timeout process-group kill, denial-never-retried / transient-retry-once policy, and approval-boundary output rejection.
- Honest boundary: process isolation on a trusted host only; no network namespace/container/VM claim; checkout stays trusted read-only.
- Verification: 81 Python tests passed (worker success, denial no-retry, transient retry once, timeout kill, environment scrubbing, unauthenticated envelope denied before execution), Node and rehearsal passed.
- Remaining NX11: container/VM isolation, console cancellation, journal-recorded attempts. Next in plan: NX12 provider budgets.

## 2026-12-20 — D27: provider budgets (NX12)

- Implemented on branch `feat/nx12-provider-budgets` (stacked on `feat/nx11-sandboxed-worker`): NX_BUDGETS caps, deny-by-default, reserve-before-call in the journal DB, settle with usage or at reservation on unknown outcome, caps/spend in console config and MCP status.
- Verification: 86 Python tests passed (budget reserve/settle, unknown-usage settlement, deny-by-default, per-request and daily caps, release), Node and rehearsal passed.
- Remaining NX12: model routing, per-project/task caps, invoice reconciliation. Next in plan: NX14 administration via reviewed PRs, NX15 virtual office live events; NX13 owner acceptance still needs the owner on Coolify.

## 2026-12-20 — NX13 login evidence + D28 administration proposals (NX14)

- Owner signed in to the VPS console successfully on 2026-12-20 (console root reached after login). NX13 remaining: NX_REVISION redeploy verification, synthetic task/event-stream check, redeploy persistence, isolated restore.
- Implemented on branch `feat/nx14-admin-proposals` (stacked on `feat/nx12-provider-budgets`): validated expert/skill proposals with fingerprint, diff preview, secret/no-op/version-bump rejection, experimental-promotion owner-approval gate, feature-branch-only apply.
- Verification: 90 Python tests passed (admin proposal preview, no-op/version-bump/secret rejection, experimental promotion gate), Node and rehearsal passed.
- Remaining NX14: console proposal UI, GitHub App PR creation, scoped rollout/rollback. Next in plan: NX15 virtual office live events and stale indicators.

## 2026-12-20 — D29: virtual office liveness (NX15)

- Implemented on branch `feat/nx15-virtual-office` (stacked on `feat/nx14-admin-proposals`): aria-live recent-events log in the office tab, stale-stream indicator (disconnected or >45s silence), overdue-task badges, complete reduced-motion CSS. Presence stays journal-derived; nothing invented.
- Verification: UI rebuilt successfully with the new office view; 90 Python tests passed.
- Remaining NX15: richer scene, per-event deep links. Next in plan: NX16 expert evaluations, NX17 design system tests.

## 2026-12-20 — D30: blind expert evaluations (NX16)

- Implemented on branch `feat/nx16-expert-evaluations` (stacked on `feat/nx15-virtual-office`): blind calibration assignments, hashed outputs, self-review denial, first-pass/rework/evidence aggregates in a private ledger.
- Remaining NX16: scheduled provider rounds (with NX09), regression comparison, console reporting. Next: NX17 design-system verification.

## 2026-12-20 — D31: design-system verification (NX17)

- Implemented on branch `feat/nx17-design-system` (stacked on `feat/nx16-expert-evaluations`): deterministic design tests for RTL, typography, focus, motion, narrow layout, contrast and accessible regions; all passing against the current console without visual changes.
- Remaining NX17: browser accessibility passes, English LTR, native mobile, asset/license inventory. Next in plan: NX18 compliance expiry reminders, NX19 security review support, NX21 operations rehearsals.

## 2026-12-20 — D32: compliance expiry reminders (NX18)

- Implemented on branch `feat/nx18-compliance-reminders` (stacked on `feat/nx17-design-system`): private obligations validation, overdue/due reporting, idempotent reminder tasks in the office journal.
- Remaining NX18: applicability evidence, source monitoring, console view. Next: NX21 operations rehearsals (backup/restore, rollback) and NX24 documentation validation.

## 2026-12-20 — D33: operations rehearsal (NX21)

- Implemented on branch `feat/nx21-operations-rehearsal` (stacked on `feat/nx18-compliance-reminders`): online backup, integrity check, isolated restore, overwrite refusal, measured rehearsal.
- Remaining NX21: scheduled backups/retention, staging separation, write-freeze/rollback rehearsals. Next: NX24 documentation validation, NX23 improvement cycle, NX25 release readiness.

## 2026-12-20 — D34: documentation validation (NX24)

- Implemented on branch `feat/nx24-documentation-validation` (stacked on `feat/nx21-operations-rehearsal`): nx_docs checker + test + CI step; repository passes with 33 decisions and 25 queue items.
- Owner shared the original ChatGPT build conversation for reconciliation; findings will be recorded here and in the decision register when read. Next: NX23 improvement cycle, NX25 release readiness.

## 2026-12-20 — Reconciliation with the original build conversation

The owner shared the ChatGPT conversation in which Core and the console were built. The shared copy is partial (most owner turns and the final answer body are not rendered), so it supplements Git rather than replacing it. Reconciled findings:

- Confirmed already in docs: provider independence, centralized standards with distributed execution, skill scoping, deterministic money logic, IBP as first onboarding target, NX09 real-client compatibility still untested, and the owner's final dashboard complaints (simulated feel, unclear repo/MCP linking, real-time monitoring) which D24/D29 now address in part; GitHub API/webhooks, the agent activity protocol and management UIs remain future work.
- Deployment facts confirmed: Coolify Dockerfile build, port 8080, /data volume, NX_EMAIL/NX_PASSWORD/NX_ORIGIN set; no NX_PROJECTS, NX_PROVIDERS or provider keys were documented as configured, so project linking and provider advice are likely still unconfigured on the VPS until the owner sets them.
- Visibility: the build chat debated public vs private and uploaded while public; D18 settled this as public with sanitized content only. Private product/security material stays out.
- Access note: a third-party connector was granted broad repository access during the build; least-privilege scoping to selected repositories remains the standing recommendation.
- Commercial sequence from the build chat (IBP readiness, iSales, NX Connect integration skills) is owner strategy context, not Core scope; Core serves it through onboarding and distribution.

## 2026-12-20 — D35: dashboard project settings, IBP first

- Owner confirmed the sequence: complete the dashboard/settings linking, then onboard and develop IBP through the system as the first trial, then other projects.
- Implemented on branch `feat/dashboard-project-settings` (stacked on `docs/chatgpt-reconciliation`): persistent project registry, /api/projects, settings UI (link form, repo links, MCP snippet, budgets), smoke coverage.
- Next: push/merge/deploy (owner approval), link IBP in settings, onboard nx-ibp with preview/apply/check and evidence-based project context, first supervised development task.

## 2026-12-20 — IBP onboarding trial started (NX02/NX22)

- Owner approved processing IBP through the system. On a local `chore/nx-engineering-core` branch in nx-ibp (base 0161656): Core preview/apply/check passed with zero drift, 127 files installed (12 ibp-profile skills, standards, roles, adapters, manifest), `docs/nx/PROJECT_CONTEXT.md` filled from repository evidence, and AGENTS.md points to the stricter local constitution GUIDELINES.md. Commit 7adf468, not pushed.
- Content assessment of IBP at the pinned revision ran read-only (52 files, 1 skipped); signals are candidates, not readiness proof. IBP typecheck/e2e were not run in this session (no pnpm; CI on the PR is the gate).
- Next: push Core stack and IBP branch for reviewed PRs (owner approval), deploy dashboard settings, link IBP in console settings, then first supervised IBP development task through console/MCP with independent review.

## 2026-12-20 — PRs merged on owner instruction; manifest secret-scan fix

- Owner instructed: merge without asking when following his and project instructions. Core PR #9 merged (4d5eed1). Dashboard redeploy from new main is the owner's Coolify action; verify /health revision afterwards.
- IBP PR #19 CI: build/typecheck passed, e2e 442/443 (one reports failure in a docs-only PR), gitleaks flagged two manifest hashes whose paths contain "api" (generic-api-key false positive). Fix: manifest schema 3 stores {path, sha256} entries; loader still accepts schema 1/2. Re-sync IBP and let CI re-run before merging IBP.

## 2026-12-20 — Interactive office (D36) and merge instruction

- Owner instruction recorded: merge without asking when following his instructions and project instructions; stop only for decisions/access only he holds.
- Core PR #9 merged (4d5eed1), manifest schema 3 PR #10 merged (ef3c648). IBP branch updated with schema 3 manifest; merge IBP PR #19 when CI is green.
- D36 interactive office implemented on feat/interactive-office: /api/experts journal-derived performance, office pulse, animated presence, per-expert record and control. UI rebuilt; office/design tests pass.
- Next: merge D36, owner redeploys Coolify from main, verify /health revision and settings, link IBP, first supervised IBP task through the console.

## 2026-12-20 — Orchestration pipeline (D37)

- Owner clarified the vision: request a service, experts who know the repo are assigned automatically per task need; advanced animated office, per-agent profile/record/events/tasks; MCP control.
- Implemented orchestrate mode in console + MCP nx_orchestrate: staged expert pipeline, briefs with repo/context/skills, automatic stage advancement, live pipeline UI with motion. Tests cover stage opening/advancement.
- Remaining toward vision: in-console execution dispatch to providers (NX10/NX11 wiring), GitHub webhooks for PR/CI state (NX07), project checkouts on server for scan, provider keys+budgets in Coolify.

## 2026-12-20 — Owner quality instruction (binding)

Owner: work with absolute professionalism; never repeat a corrected mistake; all instructions are available. Binding quality gate before any console merge:
1. Every primary capability is discoverable from persistent navigation or a visible primary action — never buried in a modal-only path (settings/MCP lesson).
2. Walk the owner flow end to end as the owner: login → find feature → act → see result → recover from error.
3. Empty, stale, denied and failure states show the next action, not a dead end.
4. Verify the deployed artifact (health + asset hash) after owner redeploy; do not claim visibility from code alone.
5. Apply registered design-source guidance explicitly and name what was applied vs intentionally not adopted.

## 2026-12-20 — D38–D52 catch-up and D53 owner correction (resume point)

This section closes a continuity gap: decisions D38–D52 were recorded in PROJECT_RECORD and merged (PRs #13–#29, CI green), but this file and CHANGELOG had not been updated past D37/D35. Summary for a provider resuming from Git alone:

- D38 design pass from registered design sources (command palette, toasts, KPI/card polish, semantic tokens, reduced-motion equivalents); competing component systems intentionally not adopted.
- D39 HTTP MCP endpoint `POST /mcp` (bearer, constant-time, journal-backed tools), rich expert profile, content-hash asset versioning.
- D40 named MCP provider registry in settings: per-provider token, read or read+write scope, hash-only storage, last-used, immediate revocation, server-side scope enforcement.
- D41 projects are a primary page («مشاريعنا»), not a settings section; settings holds system/MCP concerns only.
- D42 HTTP/1.1 handler fix for MCP through the Coolify proxy; grouped sidebar + pretitle breadcrumbs following nx-website admin.
- D43 NX Admin Hub design tokens applied (navy sidebar, canvas/line/ink scale, brand blues, radius/elevation, Tajawal).
- D44–D45 hash-routed pages with scroll restore; page composition rebuilt to Admin Hub structure (page-head card, KPI cards, section cards).
- D46 MCP GET fallback transport with identical auth/scope/handlers as POST.
- D47 persistence root cause: provider tokens vanished on redeploy; Dockerfile `VOLUME /data` plus `/health` reporting `mcp_providers` and `journal` counts. Lesson completed in D51: Coolify anonymous volumes do not survive redeploy — a named volume on `/data` is required; the owner added it 2026-12-20 and the Muse NX token now survives deploys (verified live: `mcp_providers: 1, journal: 12`). Do not ask for a new MCP token after a deploy unless the owner revoked it.
- D48 MCP `nx_project_link` tool; Muse NX connected live read+write; projects linked: ibp, nx-core, nx-website; first office orchestration pipeline launched (12 experts, 7 stages).
- D49 settings is a full page (#/settings): connectors table, add-provider form, token shown once with client config, linking instructions.
- D50 all pages rebuilt to Admin Hub composition by expert role; one owner deploy after the batch, no intermediate deploys.
- D51 docs/ADMIN_HUB_ANALYSIS.md (analysis + expert application map); interactive office floor (animated desks, presence, speech bubbles from journal, performance bars, profile modal).
- D52 owner sequencing: project linking last, complete remaining gaps, then one deploy. GitHub webhook intake (NX07): `POST /webhooks/github`, HMAC-SHA256 via `NX_GITHUB_WEBHOOK_SECRET` (503 unset, 401 bad signature), PR/CI events into the journal with idempotent replay keys; setup in docs/COOLIFY.md.
- D53 owner correction (binding): experts run through MCP providers only — never ask for AI provider API keys or budgets. No decision except by returning to the project instructions and adhering to them exactly; surface conflicts instead of inventing.

Resume point: main includes D52 (merge of PR #29). Live console checked 2026-12-20: `/health` ok, `mcp_providers: 1`, `journal: 12`, revision `unknown` (NX_REVISION build arg unset). Next: owner performs the single deploy from main; then verify `/health` and asset content, confirm provider/journal counts survive, set `NX_GITHUB_WEBHOOK_SECRET` and add repo webhooks if live PR/CI state is wanted, complete orchestration pipeline stages through MCP, then link remaining projects last, one by one (repo access per project). Project checkouts on the server (`/projects/<id>`) are still needed for scan mode; NX09 clean provider sessions remain open.

## Pending branch — intelligent acceptance and expert governance (2026-12-20)

Active review: PR #42, `enhancement/intelligent-acceptance-live-office`. Do not assume main or Coolify already includes this work. See `docs/INTELLIGENT_ENGINEERING.md` for the implementation, pending roadmap and release gates. Bilingual catalog covers 21 experts; role/shared English snapshots are captured at claim. Owner drafts are private, bilingual and accepted for reviewed PR preparation rather than runtime mutation. Explicit cross-project assets bind a read-only source separately from the target; origin/adaptation and baseline/improvement reports are required. Project intelligence intake stores private revision-bound provider-reported maps. No new product repo was modified, no model API keys or budgets added. Confirm CI on the exact final head, review and deploy only under owner control; then verify `/health` revision, persistence, actual MCP intake and scoped product pilots. Do not confuse validated attestations with independently verified evidence or a token with an active executor. Pending: real provider calibration, independent quality checks, automatic governed update PRs and approved product pilots.

## 2026-12-21 — D77 root repair candidate

Start from [Quality engine](QUALITY_ENGINE.md). Preserve existing journal and provider
records. New strict requests require classified independent families and real evidence;
legacy rows remain legacy. Local tests exercise the rules, not real providers. Next:
review this PR and final CI, provision two actual private subscribed workers and the
independent preview collector, validate an end-to-end bounded pilot, then decide rollout.
No product deployments or appearance overhaul in this change.

D77 follow-up: bounded native documentation author/reviewer adapter added; start with a disposable linked repository and independently classified Codex/Claude sessions. Actual provider execution remains a release prerequisite.

D77 staging activation: [STAGING_PILOT](STAGING_PILOT.md) documents a separate owner-deployed Coolify branch/resource and private pilot repository. The native worker now has an exact-revision, dedicated-family configuration check and strict-only documentation claim filter. Real VPS sign-ins, staging deployment, authenticated webhook delivery and actual two-provider task remain unverified. Production unchanged.

## D78 — 2026-12-21 — Real-project activation

Owner rejected a separate pilot repo and artificial task. The existing Core office
can be deployed after code review and CI, then scoped workers activated against
existing authorized projects. Preflight accepts any strict selection containing
the project (including *); worker still claims only strict documentation for its
explicit project. [Activation](STAGING_PILOT.md) supersedes D77 isolated staging
requirements. Maintain independent review, signed CI, visual gates, documentation
and owner-controlled merge. Actual subscription login and general code/design
execution remain unverified; do not claim they are live. No VPS access requested.

## D79 — Native nonvisual code extension

D78 deployed office /health observed exact merge 9751e2139d7da1db9b5f2a75e4a7050b114a892d,
two registered MCP providers, 1156 journal entries. This is not worker liveness.
D79 adds explicit code-root checks, multi-flow native claims, independent review
receipt handoff, actual Git branch fixture and fail-closed revision checks. Native
code adapter does not automatically provision preview/browser or read-only
cross-project assets. Next: owner-operated persistent worker authentication,
GitHub rights and webhook delivery on an existing project; evaluate genuine work.
No secrets, product repository writes, or VPS actions performed in this repair.
