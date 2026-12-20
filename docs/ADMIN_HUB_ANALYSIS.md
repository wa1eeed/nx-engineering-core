# NX Admin Hub analysis → NX Engineering Core console

Source: nx-website `backend/src/admin` (Tabler RTL + NX brand layer, Tajawal,
grouped workflow sidebar, hash routing with scroll restore, settings with
grouped sections incl. MCP/API tokens, KPI overview, tables, badges,
filter toolbars, toasts). Owner instruction 2026-12-20: analyze it and have
the platform experts apply it in detail; platform automation per project
instructions and the original build conversation; virtual employees visible
in an interactive dashboard.

## Expert application map
- UI/UX designer: page composition (pretitle/title/intro/tools), grouped nav,
  hash pages, scroll behavior, office floor scene.
- Enterprise UX: settings as full page, connectors table, add-provider flow,
  linking instructions, empty/error next actions.
- Design system engineer: brand tokens, tables, KPI counters, status pills,
  tabular numerals, elevation, radius, spacing rhythm.
- Motion designer: page fade, presence pulse, working-employee bob,
  reduced-motion respect; no decorative motion in operational views.
- Frontend engineer: React console build, hash routing, SSE liveness,
  content-hash asset versioning, CI verification.
- Technical lead: orchestration pipelines, MCP tools/scopes, budgets,
  deny-by-default, branch+PR execution, no automatic deployment.
- QA/release: quality gate walkthrough, deployed-artifact verification,
  persistence check via /health counts.

## Applied in console
Grouped navy sidebar with active indicator; page-head cards; KPI counters on
overview/projects/tasks/experts/roadmap/knowledge; Admin Hub tables on
tasks/roadmap/knowledge/events/connectors; status pills; filter toolbar;
toasts; command palette; interactive office floor with animated employees,
presence, speech bubbles from journal current task, performance bars, and
per-expert profile modal (record, tasks, events, control). Presence and
performance derive only from journal records; unknown stays unknown.

## Automation per project instructions
Request a service → staged expert pipeline by profile/flow → each expert
briefed with project, repo, constitution/context reading duty and skills →
stages open sequentially on completion → execution by branch+PR with CI →
owner approval for merge/deploy. MCP write scope enforced server-side;
provider budgets deny-by-default; experimental skills never auto-install;
private findings never enter public Core.
