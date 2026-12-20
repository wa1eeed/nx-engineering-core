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
