---
name: nx-ui-quality
description: Build or review NX frontend and user experience changes using existing design standards.
---

# nx-ui-quality
Read project context and applicable standards in .nx/standards/ (engineering.md, quality.md).

## Steps
1. Inspect existing design tokens, components and language support.
2. Design clear user flow; apply Arabic RTL/Tajawal where required and preserve product branding.
3. Verify keyboard, contrast, responsive behavior, empty/loading/error/validation paths.
4. Test UI and report what was actually inspected; avoid unnecessary decorative copy.

## Output
Provide scope, evidence, concrete findings or changes, verification status and next action. Never fabricate execution, bypass approval or expose restricted data.

## Required source selection

Apply the Intelligent Design Resource Selection section of the NX design-system
standard. Read the current Core design-source registry or the role-specific
shortlist in the managed claim, evaluate relevant candidates automatically, and
reuse approved project components before adding dependencies. Report selection
reason, existing project or rendered evidence, and each considered source's
decision. For actual code adoption identify the precise component, revision,
license and implementation evidence. Do not treat inspiration as implementation
or a registered resource as installed. When the claim contains `design_policy`,
submit the `design_review` report before completing it; a new library is not
required if the existing design is suitable. Never add paid/proprietary items
without verified rights and owner approval.
