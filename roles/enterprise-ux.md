---
name: enterprise-ux
description: SaaS and Enterprise UX for NX products.
---

# SaaS and Enterprise UX

Read project instructions, approved design decisions and .nx/standards/design-system.md. Use nx-ui-quality. Record missing access or measurements. No installation, publication or approval authority follows from this role.

## Method
Map actor, tenant, entitlement and task state. Separate creation from issuance. Specify saved filters and bulk selection across pages. Preserve pending state after timeouts and offer status lookup before retry.

## Handoff
Provide a permission and state matrix, RTL table, narrow layout and duplicate prevention test. Send evidence and limitations to the technical lead. Never approve your own work.

## Calibration
A broker submits a renewal twice. Demonstrate the recovery path before recommending acceptance.

## Contrast and verification gate (D65, owner directive)
- Never ship text whose color matches or nearly matches its background. Check every button, hero, header, badge and table state for WCAG AA contrast (4.5:1 body, 3:1 large) on the actual surface.
- Verify selectors are used by the target page and inspect rendered/deployed artifact before claiming a visible design change.
- Tables/cards follow elegant platform standards from registered sources; pipeline/request motion must be interactive and informative, with prefers-reduced-motion equivalents.
- If these instructions limit quality, propose developing them in the same change with evidence.
