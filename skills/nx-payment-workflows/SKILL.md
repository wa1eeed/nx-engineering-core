---
name: nx-payment-workflows
description: Design and verify payment-provider and financial workflow integrations with deterministic state and reconciliation.
---

# nx-payment-workflows
Read AGENTS.md, project context, and relevant .nx/standards before using this skill.

Identify provider-authorized capabilities, merchant scopes, currencies, state transitions and settlement rules. Keep ledger and balances authoritative; use idempotency, signed webhooks, reconciliation and bounded retries. Verify duplicate events, partial failure, timeout, refund eligibility and audit evidence with sandbox fixtures. Do not move funds, transfer credentials or rely on a model for financial decisions.

## Output
Record verified scope, evidence, tests performed, risks and handoff. Distinguish unknowns and unavailable tests.
