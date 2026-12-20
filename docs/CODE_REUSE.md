# Code reuse across NX repositories (owner instruction 2026-12-20)

Experts may quote/copy code itself from NX Admin Hub and any NX repository
on GitHub they are given access to, and apply it to the console or to any
future project, instead of only analyzing and reimplementing.

Rules (per project instructions):
- Owner repositories: reuse as-is is allowed; record source repo, path and
  commit/PR in the decision register and in the receiving repo docs.
- Third-party code inside those repos keeps its license (e.g. Tabler MIT,
  Tajawal OFL): keep license notices, check per-file license before copying.
- Adapt only what integration requires (tokens, RTL, data wiring); do not
  rewrite working components without justification.
- A named component from any NX platform may be taken as-is on owner request:
  experts extract it, wire its data, test it, and ship by branch+PR+CI.
- Secrets, credentials and product data never travel with copied code.
- Register reused sources in registry/design-sources.json by expert role.
