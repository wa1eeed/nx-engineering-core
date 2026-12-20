# NX design system

New NX surfaces start with Tajawal, semantic colors, logical spacing, visible focus and reduced motion. Use licensed font files and test fallbacks. Existing product rules take precedence for identity. Record differences and seek a decision before migration. Escalate conflicts with mandatory accessibility requirements.

The Core design/foundation.css is opt-in web source. Inspect the product stack before adapting tokens. Keep shared semantics, product themes and platform controls separate. Never load web UI into native apps by assumption. Preserve one compatible component family. Prefer existing code over a new dependency.

Test keyboard, screen readers, zoom, RTL and LTR at narrow and wide widths. Include mixed identifiers, long names, denied access, empty, stale, failure and recovery states. Bind agent activity to dated events and display missing telemetry as unknown. Give every animated view a text equivalent.

For reuse record component, owner, context, license, version, source, sanitized example, accessibility results, measured impact and rollback in a reviewed ADR. Retire superseded variants with migration notes. Never transfer customer data or proprietary product assets into shared examples.

## Intelligent Design Resource Selection

Every new screen, visual redesign or interaction improvement starts by inspecting
the approved project design system and the current NX design-source registry.
The owner supplies the outcome, not a library list. Select relevant sources by
role, project type and compatibility; use existing approved components first.
Consider necessary typography, icons, layout, accessibility, responsive/native
behavior, empty/loading/error states, and purposeful motion. Do not import all
libraries, duplicate the token system, or force decorative effects.

Record what was considered, the reason, what was actually applied, the exact
source/component revision and rights, and the project implementation or review
evidence. A reference or registered source is not evidence of implementation.
For user-owned project code, follow the code reuse policy and preserve local
branding. Reject unverified rights, incompatible platforms, conflicting
standards and unapproved paid components. The design reviewer independently
checks the rendered experience, evidence and decisions. A structured report
is required for newly created managed design assignments; see the Core
managed services guide. For direct provider work, record the same evidence in
the target repository's design decision/handoff and submit a reviewed PR.

## D67 measurable precision gate

One consolidated design-system layer; zero `!important`; no generic element rule may override a component surface; every button/hero/badge/table state declares background and foreground together with WCAG AA contrast (>=4.5:1 normal text, >=3:1 large/UI); RTL at 390px and desktop without horizontal overflow or squeezed/vertical text; modals contain no page chrome; automated tests fail on these breaks and browser acceptance checks computed contrast. Applies to all experts in every project.
