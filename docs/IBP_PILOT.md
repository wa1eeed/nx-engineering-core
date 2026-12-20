# IBP pilot acceptance plan (not yet executed)

1. Identify exact private IBP repository and obtain narrow access. Read repo structure, dependencies, test commands, current policies and CI. No production credentials or customer records.
2. Create isolated feature branch and install Core using preview/apply/check. Resolve collisions before writing. Confirm no unrelated diff.
3. Complete PROJECT_CONTEXT.md with code/README references: stack, quote/policy/renewal workflows, roles, tenant boundaries, commands, data classifications, deployment paths and known gaps. If facts cannot be verified, mark unknown.
4. Start fresh sessions in installed Claude Code, Codex and Muse Code clients. Record version, project trust status, actual instruction discovery, skill discovery, role usage and permission behavior. Test on the same synthetic, read-only security-review or contained unit-test task.
5. Compare evidence: accurate architecture understanding, no unsupported assumptions, successful tests, appropriate tenant/auth handling, useful handoff, time and cost. A failed client gets a small compatibility adapter and a repeat test, not a broad privilege increase.
6. Independent security review of generated instructions and scripts. Review PR and obtain owner decision before merge. Production remains untouched.
7. Only then choose a second real project and consider automated update PRs and a reusable GitHub template.

Pass: all three clients locate applicable policy, explain scope, produce reproducible evidence and a usable handoff without unauthorized access; existing project tests pass or failures are transparently triaged. No software or regulatory assurance is implied.
