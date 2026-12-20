# Engineering handoff log

The [launch matrix](LAUNCH.md) owns milestones. [Start here](START_HERE.md) owns onboarding. Use this log for dated checkpoints and handoffs. Record the real commit and CI run in the linked pull request. Append superseding decisions rather than rewriting history.

## 2026-12-20 — Required checks

- Baseline [PR 4](https://github.com/wa1eeed/nx-engineering-core/pull/4) added a private queue. One passing job previously satisfied the job-presence check. That did not establish coverage.
- Added a Core-specific inventory and a separate read-only workflow for main pushes. The CLI now requires an explicit policy and live refresh before a queue gate can clear. A legacy jobs export alone is insufficient.
- Added a deterministic worker to reproduce one assigned content observation without dispatching a model. Run [the documented exercise](CHECK_INVENTORY.md) before changing it. Test wrong revisions, skipped checks, replay, missing evidence and stale assignments.
- Verify the first inventory run on GitHub after merging. PR validation alone cannot establish that a post-merge workflow executed. Confirm repository and event scope before adapting to any product.
- Remaining: private authenticated identities, durable multi-device storage, sandboxing, signed or otherwise authenticated provider results, independent review, provider trials, recovery exercises and owner release approval. Keep sensitive follow-up inside the affected product.

## 2026-12-20 — Verified cloud checkpoint and response intake

[PR 5](https://github.com/wa1eeed/nx-engineering-core/pull/5) merged at e6e3ce2f96cbc1ec9e272bb084c37895b2bf6876. [Main checks](https://github.com/wa1eeed/nx-engineering-core/actions/runs/50579799986) passed. The [automatic observer](https://github.com/wa1eeed/nx-engineering-core/actions/runs/50579838413) reported installer attempt 1 on that revision, with deployment authorization false. This verifies one configured workflow in Core only.

The [queue protocol](QUEUE.md) now includes a blank return form and scope validation. The synthetic exercise includes a provider-shaped return, explicit separate review and reopening. It does not test native client conformance. Next run a clean session per provider with sanitized data, compare evidence and record actual tool versions. Before multi-user operation enforce authenticated identity, reviewer separation, expiry, revocation and secure private storage outside public Core. Continue to use the launch matrix for unresolved gates.

## 2026-12-20 — Private console pilot

Read [the 25-item queue](RELEASE_QUEUE.md) and [console handoff](../console/README.md). The private source revision, rebuild instructions, access boundary, verification and missing checks are recorded there. A successful deploy does not verify signed-in task persistence. Start with NX13, then NX09 and NX10. Keep the independent private security review open. No public repository contains operator records.

## Self-hosted transition — 2026-12-20

Follow [Coolify](COOLIFY.md). The root Dockerfile uses console/app/page.tsx and scripts/nx_office.py. Older D1 server code is excluded. Verify the CI image check and actual VPS login, volume, origin, event stream and recovery with synthetic data. The prior hosted demo is independent. Migration and retirement require separate confirmation. The review CLI and web journal remain separate. Next integrate authenticated worker packets, budgets, repository synchronization and isolated PR execution.
