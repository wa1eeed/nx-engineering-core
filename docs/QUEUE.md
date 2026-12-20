# Private review queue

Run from a trusted Core checkout using Python 3.10+, Node.js and Git. Start with the synthetic rehearsal. It creates and removes a temporary Git repository and SQLite database. No provider, secret or external project is required.

~~~sh
python3 scripts/nx_rehearse.py
~~~

Expected result: nine initial controls, zero duplicate changes, explicit assignment and acceptance, an application rollback review reopened after a commit, twenty events and a blocked gate. A control is a review obligation. An open row does not establish a defect.

## Private workflow

Use a private directory on an authorized machine or restricted cloud workspace with protected persistent storage. Keep the directory outside all Git trees. Restrict access and protect backups. Never upload the DB, raw logs or populated exports to public Core. These shell examples assume a POSIX environment.

~~~sh
umask 077
PRODUCT=/path/to/authorized/checkout
PRIVATE=/path/to/private/directory
REV=$(git -C "$PRODUCT" rev-parse HEAD)
python3 scripts/nx_assess.py "$PRODUCT" > "$PRIVATE/controls.json"
queue() { python3 scripts/nx_queue.py "$PRIVATE/reviews.sqlite" demo api "$@"; }
queue import "$REV" "$PRIVATE/controls.json"
queue list
~~~

Use stable project and component labels. Supply the latest sequence from the selected row. Replace example numbers below. Use non-sensitive case IDs instead of proof text. Only assign a reviewer who is independent of implementation.

~~~sh
queue assign application-rollback 2 reviewer case-123 2030-01-01
queue packet application-rollback 10 > "$PRIVATE/packet.json"
queue accept application-rollback 10 reviewer drill-123
queue reopen application-rollback 11 reviewer regression-123
queue jobs "$REV" "$PRIVATE/jobs.json"
queue export > "$PRIVATE/office.json"
queue gate "$REV" --policy "$PRIVATE/required-checks.json"
~~~

Import office.json in [the local viewer](../design/office.html). The state filter applies to current cards. History retains the project timeline. A role is a suggested owner. The CLI records assertions by the operator, without authenticating reviewer identities. External job numbers distinguish separate executions. For stable check identities use [live inventory](CHECK_INVENTORY.md) with a separate reviewed policy. The jobs example shows the legacy offline importer.

## State and safeguards

A transaction appends history under project, component and control. Matching current revision and evidence imports are no-ops. Changed revision, coverage or evidence conservatively restarts review and preserves dates and reviewer. A missing signal never closes work. Re-importing older evidence can reopen work, so pin the intended commit. The latest sequence guards stale edits. Reject partial control sets and job pages. See [input contracts](EVIDENCE_REVIEW.md).

Gate exit 2 reports review blockers. Missing release controls, skipped scan coverage, stale acceptance, unresolved job failures and missing policy or any unverified required check at the revision block the review. A failed or inconclusive job on the current revision remains blocking even after acknowledgment. Recheck on a fresh revision and review historical failures. Exit 0 only covers these imported records. The tool cannot tell whether all required workflows were supplied. Configure trusted required checks separately. No exit code authorizes deployment. Invalid input exits with an error.

SQLite is a single-workspace pilot. History is append-only through this CLI, not tamper-proof. It has no network synchronization or role enforcement. The viewer limits are 2 MB and 2,000 events. Do not partition history to bypass review requirements. Production needs authenticated project isolation, verified source ingestion, event pagination and retention policy.

## Provider handoff

The packet command prepares a private read-only brief after assignment. It includes the current role guide, pinned revision, evidence locations, expected output and an empty permission list. Only export for an authorized environment. Review paths before sharing. The command refuses stale or closed sequences. Existing copies cannot be revoked. The brief does not start a model, enforce a sandbox or authorize any access. Require a restricted tool configuration, verify the sequence again on return and review the resulting evidence independently.
