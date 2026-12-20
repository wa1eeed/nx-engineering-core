# Intelligent engineering and owner-facing acceptance

## Operating contract

The owner chooses a linked project and describes the outcome in a sentence (up to 3000 characters). The console generates a title of at most 120 characters unless an explicit short title is provided. It preserves the full request. The central workflow supplies the relevant project profile, role, skills, sources and acceptance criteria automatically. The owner does not need to name an expert or repeat engineering standards. See [the global skill](../skills/nx-intelligent-engineering/SKILL.md) and [engineering baseline](../standards/engineering.md).

Every role evaluates resources applicable to its work: relevance, compatibility, rights, risk, evidence and cost. Registered resources are options, not mandatory dependencies. The design catalog is available when relevant, including agent-office interaction references. Use a single compatible design language, truthful activity, readable states and reduced-motion support.

## Evidence and boundaries

- Bind the request to its exact linked repository and project context. Identify the real component, route, stylesheet, subsystem or workflow before changing it. An ambiguous or missing target requires clarification, not another project's implementation.
- Provide target/revision and role-appropriate acceptance evidence. For design include a rendering of the actual target, scoped visual changes, responsiveness, contrast, accessibility and a review of unintended regression. Evidence supplied by a provider is an attestation, not an independently verified fact.
- A completed change or reviewable PR is not proof that a deployed artifact matches it. Pending release verification is separate; record the observed environment, URL, revision and evidence after an authorized deployment. The office never grants deployment authority as a side effect of a request.
- Keep product-specific evidence and technical documentation in the relevant project. Shared learning proposals include plain-language rationale, scope, effect, source and evidence. Owner acceptance authorizes preparing a reviewable PR only. Do not auto-promote incomplete or unreviewed proposals.
- Active status requires a valid managed claim and a fresh feed. A registered connector is not a running provider. Requests can queue while no authenticated external MCP executor is operating. A paused scene never invents work or private thoughts. See [managed services](MANAGED_SERVICES.md) for execution and the optional separate runner.

## Verification and continuity

Use synthetic fixtures to exercise request routing, claim, progress, evidence rejection, closure, learning and UI event updates. Run the Python and Node checks and build the VPS bundle. Before release, verify current branch and tests; after an owner-authorized deployment, verify the actual published revision and visual surfaces. A local test cannot establish live third-party provider availability or production readiness.

The runtime contract is versioned so historical work is not retroactively represented as having passed new acceptance checks. New providers must consume the versioned packet, send progress against their live lease and return the structured acceptance fields before completion. If their adapter cannot do so, the task remains open with an explicit blocker.

## Change record

This update extends the existing managed service and office rather than replacing the database or introducing a model API. The acceptance brief and evidence validator are implemented in `scripts/nx_engineering_evidence.py`; the office journal, MCP work contract and runner carry the versioned fields. The owner UI exposes the exact evidence, pending deployment review and the knowledge review fields. The new spatial office is original and uses the [AffectUI provenance](../console/app/vendor/affectui/PROVENANCE.md) for an actual MIT component. The design catalog retains both office reference repositories.

Historical jobs remain readable; new requests use the improved contract. An existing provider must update its report and adapter if it does not yet supply the evidence fields. Keep the persistent named volume for the office database and retain the previous image/revision for rollback. No live provider session, deployed artifact, product code or production data was modified by this source change.

## Approved engineering direction: preserve, improve, prove

Existing products are the authoritative baseline, not blank canvases. The goal is to raise the quality of the requested surface while preserving established behavior, contracts and unaffected design. Respect the target project's constitution, existing solutions, brand and deliberate decisions. Where a project decision conflicts with a shared policy, report the conflict and resolve it through approved governance; never silently overwrite product rules. Improvements must be proportional to the requested outcome; innovation is expected, speculative rewrites are not.

For every improvement request:
- Before editing, identify the actual user journey, routes, components, API contracts, schema, test coverage and relevant approved project decisions at a known commit. Record the baseline and evidence that is applicable to the change, including rendered views for UI work.
- Define observable improvement and preservation criteria. Investigate existing project solutions and approved resources, and compare alternatives. Preserve unrelated modules, public contracts, access controls, data, workflows, visual identity and performance budgets unless a deliberate scoped change is approved. Do not treat an aggregate quality score as permission to waive a critical regression.
- Implement using isolated branches, reviewable diffs, compatible patterns, bounded migrations and rollback where needed. A redesign may intentionally change a named surface; surrounding surfaces and existing meaningful behavior remain protected. If a desired change requires broader scope, request authorization with evidence and alternatives.
- Compare candidate against baseline in the same environment where feasible. Record actual tests, accessible rendered UI, functional and visual regression, performance and relevant security checks. No claim of improvement without observable evidence; mark unknowns and failures. If material regression remains, block closure, correct and retest; record reasons, not optimistic success.
- An independent reviewer should inspect material changes with direct evidence; a different expert persona using the same executor is not proof of independent verification. Risk-based review and provider evaluations remain separate from author attestations. Preserve owner deployment and cross-repository authorization.
- Record product-specific decisions, code, tests, documentation and release notes in the receiving repository. Record reusable methods and lessons separately as governed proposals. Maintain an auditable link to exact revisions and evidence.

## Approved extension roadmap (not yet fully implemented)

1. Stabilize the pending office/acceptance changes through actual browser CI, preserve persistent data and verify the reviewed release before owner deployment.
2. Deepen project intelligence: inspect authorized repositories at pinned revisions; discover stack, architecture, data and trust boundaries, real screens/routes, contracts, existing decisions and capability inventory. Record verified facts separately from uncertain findings; refresh on revisions and never infer access from registration. Do not automatically write to newly linked products.
3. Expand the quality engine: baseline-to-candidate comparison, risk-based independent review, concrete non-regression gates, documentation change verification, rework with bounded retries, calibrate experts and providers on comparable tasks. Existing structured evidence validation is attestation, not proof of each reported observation.
4. Add engineering asset intelligence under the existing code reuse policy: identify source and target repo, exact path and revision and requested asset type (design, component, engine, module, workflow, architecture or feature); reuse compatible owner-authorized code rather than recreating it unnecessarily. For design preserve requested visual and interaction structure and adopt target identity; for functional reuse preserve semantics, adapt data/auth/dependencies, test and document provenance. Choose direct reuse, adapted reuse, versioned shared package/service or architecture pattern by compatibility and cost. No product data, secrets or unlicensed third-party assets are copied. Product-to-product write, private asset publication and new shared service adoption remain separately scoped.
5. Add intelligent policy governance: owner chooses reference, skill, mandatory standard or experimental status; scope is selected projects, eligible existing/future projects, sector, or central only; exclusions, version pins, conflicts and impact preview precede approval. Policies may recommend projects automatically; the owner retains control over scope and approved delegation. Acceptance authorizes reviewed versioned changes and scoped update PRs, not unreviewed production deployment. No self-promotion of instructions by experts. 
6. Prove real MCP-only executor operation, routing and independent evaluations with authorized external clients; do not add model API keys or budgets or infer continuous execution from a token. Display actual claims and verified evidence, not simulated work.
7. Complete the control center and acceptance pilots: one genuine scoped product improvement and one approved cross-project asset reuse, both maintaining product baseline, reviewable PR/CI, separate post-deploy verification and project-local documentation. Prove provider portability and continuation without this conversation.

These are approved design requirements and release gates, not a statement that the corresponding automation is already complete.
