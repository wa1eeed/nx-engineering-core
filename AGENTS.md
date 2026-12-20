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
