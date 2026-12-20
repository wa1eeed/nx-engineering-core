# Changelog

## Unreleased — design records
- Dashboard project settings (D35): persistent project/repo registry in the console, MCP configuration snippet and budget display; IBP is the first onboarding trial.
- Add documentation continuity validation (D34) to CI: links, decisions, release queue, entry points.
- Add journal backup/restore rehearsal (D33) with integrity checks and overwrite refusal.
- Add compliance expiry reminders (D32) with private obligations and idempotent journal tasks.
- Add design-system verification tests (D31): RTL shells, contrast, focus, reduced motion, accessible live regions.
- Add blind expert evaluation harness (D30) with hashed outputs and reviewer/provider separation.
- Virtual office liveness (D29): accessible live event log, stale/overdue indicators, full reduced-motion handling.
- Add administration proposals (D28): validated expert/skill changes with fingerprint, diff preview and feature-branch-only apply for reviewed PRs.
- Add provider budget caps and spend ledger (D27): deny-by-default, reserve-before-call, settle with reported usage or at reservation.
- Add bounded worker runtime (D26): envelope-gated isolated subprocess with rlimits, timeout kill and strict retry policy for evidence reproduction.
- Add authenticated dispatch envelopes (D25): HMAC-signed assignments with audience, expiry, revocation and single-use nonces, plus signed provider returns verified before queue intake.
- Add operator MCP server (stdio, read tools by default, write-scope idempotent task creation in the shared journal), dashboard/MCP repository linking for the central and project repos, and decision D24 with docs/MCP.md.
- Report deployed revision and version from the console `/health` endpoint (NX_REVISION build argument) so the VPS build can be verified against the reviewed commit; correct stale console handoff and owner-guide notes to the D23 self-hosted target.
- Add independent Coolify image, persistent owner journal, session login, live event updates, local planning and read-only scanning plus optional provider advice.
- Add release owners and acceptance checks, portable console application layer, catalog generation and database fixture tests.
- Validate scoped provider response forms without auto-approval. Record the verified first main observer run.
- Require explicit live workflow inventory for queue review. Add Core main checks, read-only verification, deterministic packet reproduction and handoff log.
- Add private SQLite review history, evidence-based reopening, advisory gate, viewer filters, launch matrix and synthetic CI rehearsal.
- Add maintainer handoff, root Claude entry and cross-provider continuity checks. Correct public repository guidance.
- Add bounded content assessment, line evidence and redacted workflow job import. Distinguish check success from approval.
- Add six design roles, four routes, scoped CSS, path-only discovery and offline event viewer.
- Catalog 45 design sources and add offline scope and reviewer filtering.
- Document continuous engineering, autonomy boundaries, regulatory scoping, assurance evidence and the shared government integration role and workflow. No runtime changes.

## 0.2.0 — scoped registry and upstream adaptations
- Versioned JSON registry for Global, Sector, Project and Experimental skills.
- Profile and project identity resolution; persistent explicit experimental opt-ins, revocation and safe pruning of unchanged managed skill files.
- Schema 2 installation manifest retains compatibility with schema 1.
- Adapted three pinned Anthropic skill guides and three VoltAgent role definitions with exact upstream license/provenance; no upstream executable scripts.
- Added insurance, payment, trust and project workflow skill guidance. Product profiles are onboarding assumptions, not inspected product facts.
- Read-only JSON catalog CLI and control-plane integration contract for a future Admin Hub module.
- Automated installer/scope tests; no remote project onboarding or actual native agent testing yet.

## 0.1.0 — initial starter
- Vendor-neutral engineering, security, quality, delivery and architecture policies.
- Portable agent skills and role guidance, with separate Claude/Muse role adapters.
- Safe preview-first installation, manifest drift checks, and non-destructive upgrades.
- Product-specific context prompts, handoff templates and IBP pilot.
- Local automated tests; native agent interoperability is not yet empirically certified.

## 0.3.0 review build
Added English documentation templates, a documentation role, a change-impact helper and synthetic API examples.
Fifteen role guides, linked resources, five workflow plans, calibration examples, upstream monitoring and IBP renewal routing tests. Native provider performance remains unmeasured.
