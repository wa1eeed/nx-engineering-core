# NX Engineering Core — maintainer instructions
This repository is an internal standards distributor, not a product runtime.
- Source files are authoritative. Update standards, skills, profiles and roles once; generate tool adapters through scripts/nx_sync.py.
- Keep bootstrap offline, dependency-free, reviewable and non-destructive. Never add secrets, production endpoints, tenant data, or broad tool permissions.
- All changes require tests and a reviewed release. Run python3 -m unittest discover -s tests -v before submitting.
- Do not write to external project repositories or publish versions without explicit scope and owner approval.
- Distinguish implemented, tested, and proposed functionality. Preserve backward compatibility and document changes.
Update docs/PROJECT_RECORD.md, README, relevant guides and CHANGELOG with material changes. Use English for new technical content. Preserve translations.

## Session continuity
Read [START_HERE](docs/START_HERE.md) before selecting work. Verify the current branch, open PRs and relevant decisions. Run both Python and Node checks. Update the documented next step, evidence and unresolved questions with each material handoff. Never rely on prior chat access.

## D80 expert constitution (owner, 2026-12-25)
All expert work follows docs/EXPERT_CONSTITUTION_D80.md: classify project first, identity-scope separation (NX identity only on NX/company surfaces), sources fitting project type and actually applied with license evidence, two divergent creative directions, professional complete work, anti-partial/anti-flattery audit, deployed-surface evidence with owner visual acceptance, documentation in the same change, visible claim/progress/finish. Legacy D65-D72 gates are history where they conflict. tests/test_d80_constitution.py enforces coverage of every role/standard.
