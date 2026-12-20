# NX Engineering Control Center — integration contract, not a running application

## Source of truth and registry
GitHub is the authoritative source for versioned files. The future NX Admin Hub module reads the repository at a reviewed commit and displays the skill catalog. Project installation records (manifest and .nx/skill-selection.json) establish which skills and versions actually reached a project. The control-plane database may cache metadata, task events and approvals; it may not silently become the source of executable skills or security policies.

v0.2.0 exposes:
- registry/skills.json: unique ID, scope, version, status, sector/project selectors, origin.
- registry/profiles.json: project profiles and their sector membership. Verify these assignments during onboarding; change by reviewed PR.
- registry/skill-registry.schema.json: structural contract for future forms. The Python validator additionally checks uniqueness, sector references, file identity, provenance and disallows unreviewed assets.
- scripts/nx_catalog.py: read-only JSON catalog and profile-specific selection. Run locally or in a trusted isolated CI job from an exact reviewed commit.
- .nx/manifest.json schema 2: applied version, project identity, selection, hash records. .nx/skill-selection.json includes metadata. Hashes indicate drift, not authenticity or access control.

## Mutation lifecycle (future implementation)
Draft -> validate structure, license, scope, script safety and provider portability -> independent review and tests -> open PR -> owner approves appropriate scope -> merge/ref pinned release -> per-project update PR -> verify applied manifest after merge -> report failures and retry safely. Draft and retired skills are excluded. Experimental skills must be explicitly opted into each project; never silently promoted to active or distributed. A scope reduction previews removal of unchanged managed skills and requires explicit pruning; drift blocks the entire update.
Skill edits increment skill version; release changes must update Core version. Do not copy existing code or credentials into public repos. Do not treat a draft or release as applied until verified on target project.

## Proposed API boundaries for the future dashboard
- Catalog reads: return verified scope, version, description, provenance, affected projects and proposed change count.
- Change proposals: validate schema and permitted files; create branch and reviewable PR with an idempotency key, exact base SHA and diff. No direct main write by dashboard, no arbitrary execution of user-entered scripts.
- Deploy release: create project update proposals using approved release commit, explicit targets, branch protection and tests. Rollback by approved earlier version/PR; if data migrations are involved a separate safe operational plan is required.
- Access: narrow GitHub App installation per permitted repository; server-side authorization, scoped short-lived credentials in secret management, separate reviewer/approver, redacted audit. No tokens in Git, no user broad write by default.

## Proposed task activity record
The future collector should store actual events, not inferred completion from LLM prose. Each record includes schema, event_id (idempotency), timestamp, project_id, task/issue identifier, provider/client if known, run_id, branch/commit if known, state, optional explicit progress measured by real steps, evidence references and sanitized error code. Never store raw prompt/response, customer data, secrets, or invented percentages by default.
Events: queued, started, awaiting_approval, change_proposed, checks_passed, checks_failed, merged, staged, deployed_verified, blocked, cancelled. GitHub events verify repository changes; agent-side telemetry requires explicit instrumentation and approved tool/client access. Live visibility into an uninstrumented local agent is not possible. Costs require actual provider telemetry; absent data remains unknown.

Update (D23/D24, 2026-12-20): the owner dashboard now runs self-hosted on the company VPS (see COOLIFY.md) with repository linking, and an operator MCP server (scripts/nx_mcp.py, docs/MCP.md) exposes read tools plus write-scope idempotent task creation against the shared journal. Still not implemented: GitHub App write access, auto-dispatch, webhook receiver, telemetry collector and delegated third-party MCP. The registry and offline resolver remain the foundation.
