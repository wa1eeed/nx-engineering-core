# AffectUI component provenance

- Source: https://github.com/flohoeller/affectui
- Revision: `e38ca818aefe5defe8aa6a464e2e84dd7884f3a8` (D70 vendoring; ThinkingLoader originally `8e46c90d65284c57d4b476fb3ac65b1a3ac61a05`)
- License: MIT; see adjacent LICENSE (upstream text). Free components only; no Pro assets.
- Vendored actual components (one file each, styles inside, React only):
  button-clean, card-clean, badge-clean, avatar-clean, decision-inbox-clean,
  tool-call-card-clean, text-field-clean, empty-state-clean,
  progress-tracker-clean, segmented-control-clean, separator-clean,
  spinner-clean, thinking-loader-clean, motion/number-ticker.
- Local changes: none to component source. NX wrappers pass Arabic labels,
  journal-derived state only (no simulated activity), NX identity colors via
  surrounding shell. DecisionInbox decisions are server-authoritative:
  onDecide posts to /api/learning and the card leaves pending only from
  server-confirmed state (optimistic hide with rollback on failure).
