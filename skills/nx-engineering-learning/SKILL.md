---
name: nx-engineering-learning
description: Capture verified learning from completed engineering work, classify its scope and prepare reusable assets for review.
---

# Engineering learning

For each completed service, the documentation engineer reviews the other experts' evidence. Consider whether the work added a reusable implementation, a procedure, a standard, a design/source reference, or product-specific knowledge. Record the source revision, path, license/rights, target context, evidence, compatibility, privacy and proposed scope. If there is no reusable lesson, record a reason.

- A component is code with its own examples and tests; a skill is a repeatable method with prerequisites and evaluation.
- A reference is a curated source; a standard is a reviewed expectation; product architecture, APIs, decisions and private evidence stay in that repository's documentation.
- Global, sector, project and experimental scopes are explicit. Product secrets, data and proprietary private assets never enter public Core. Shared proprietary artifacts use authorized private repositories.
- The office stores proposals, not approved executable instructions. An owner-reviewed proposal becomes a branch/PR with tests and versioned changes to the relevant registry, component or documentation. Apply a pinned release to only the appropriate projects via reviewed update PRs. Never silently promote a proposal or change production.
- Acknowledge untested evidence and avoid claiming an independent review if one provider performed multiple roles.

For every non-empty proposal, write the owner-facing explanation in the owner's language: what is changing, why it matters, where it applies, what acceptance authorizes, and concrete supporting evidence. Include the source. Unexplained proposals must be clarified before approval; a prior proposal without these fields is not evidence of approval or adoption.
