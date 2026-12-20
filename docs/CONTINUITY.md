# Engineering handoff log

The [launch matrix](LAUNCH.md) owns milestones. [Start here](START_HERE.md) owns onboarding. Use this log for dated checkpoints and handoffs. Record the real commit and CI run in the linked pull request. Append superseding decisions rather than rewriting history.

## 2026-12-20 — Required checks

- Baseline [PR 4](https://github.com/wa1eeed/nx-engineering-core/pull/4) added a private queue. One passing job previously satisfied the job-presence check. That did not establish coverage.
- Added a Core-specific inventory and a separate read-only workflow for main pushes. The CLI now requires an explicit policy and live refresh before a queue gate can clear. A legacy jobs export alone is insufficient.
- Added a deterministic worker to reproduce one assigned content observation without dispatching a model. Run [the documented exercise](CHECK_INVENTORY.md) before changing it. Test wrong revisions, skipped checks, replay, missing evidence and stale assignments.
- Verify the first inventory run on GitHub after merging. PR validation alone cannot establish that a post-merge workflow executed. Confirm repository and event scope before adapting to any product.
- Remaining: private authenticated identities, durable multi-device storage, sandboxing, signed or otherwise authenticated provider results, independent review, provider trials, recovery exercises and owner release approval. Keep sensitive follow-up inside the affected product.
