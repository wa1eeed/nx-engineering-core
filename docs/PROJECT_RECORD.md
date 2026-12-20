# NX Engineering Core decision register

Technical baseline for maintainers. Reviewed against v0.2.0 and the proposed v0.3.0 branch. Verify current merge and runtime status before continuing. This record captures decisions and rationale without private conversation content.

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
Evaluate internal platform operations and delegated third-party use separately for every feature. See [MCP policy](../standards/mcp.md). Role, workflow and worksheet are available in the review branch. Provisioning, runtime enforcement, live integration tests, SDK and gateway remain product work.
