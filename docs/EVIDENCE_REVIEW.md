# Evidence review

Use an authorized Git checkout. Run from Core. Keep files private and outside public source control.

    python3 scripts/nx_assess.py /path/to/product > /private/controls.json
    python3 scripts/nx_assess.py /path/to/product --events Demo > /private/events.json
    python3 scripts/nx_jobs.py /private/jobs.json FULL_COMMIT_SHA Demo > /private/checks.json

Open design/office.html and import one output at a time. For line references use controls.json. For an observation timeline use events.json. Its timestamp records assessment time. NX Scanner performs the check. Suggested owners have not performed work. The viewer shows up to five evidence paths per control. Inspect the private JSON for the full set.

The assessment checks a bounded subset of root and docs Markdown, design guides, workflow YAML, named schema files, main.ts and stories in HEAD. It excludes symlinks, oversized files (256 KiB), invalid UTF-8 and most hidden paths. Limits are 240 files and 8 MiB. Skips are counted for eligible paths. Inputs are never executed. Output includes paths and line numbers, not source text. Treat even paths as confidential.

Candidate means a lexical match within a file. It can describe future work or unrelated features. Unknown can reflect other languages, layouts or naming. Review release items first when relevant. The gate field is a triage hint only. Verify scope, actual implementation and dated operational results before reporting closure. Keep equivalent controls and product decisions. Never open automatic remediation from missing keywords.

For execution evidence supply one complete trusted GitHub Actions jobs export, including total_count. Confirm project provenance separately. The converter checks revision and run consistency, omits logs and raw job names and exports identifiers. A passed check differs from independent acceptance. Failed checks need triage. Skipped or cancelled work remains unknown. Jobs routed by name require owner confirmation. A failed credential scanner warrants restricted review, immediate revocation and rotation of confirmed exposed credentials, usage review and a clean rerun. Never copy raw findings into a public issue. Do not disable checks to obtain green status.

This workflow is offline. No polling, agent execution, credential access, formal certification, automatic approval or product writes.
