# Required checks and reproduction

## Authority and data flow

The public [Core policy](../registry/core-checks.json) applies to Core main pushes only. For another project store a reviewed policy privately. Pin the repository, project, component, branch, event, numeric workflow ID, workflow path and exact job names including matrix suffixes. Each job maps to a role. Before approval compare the list against actual required checks and product risks. The policy is an operator assertion. This tool does not read branch protection settings or certify completeness.

[Core checks](../.github/workflows/core-checks.yml) run on PRs and main pushes. The [inventory workflow](../.github/workflows/check-inventory.yml) follows completed same-repository main push checks using read-only Actions and contents permissions. It checks out the default branch, reads metadata from GitHub and writes a run summary. It does not fetch logs, artifacts or PR source, create releases, modify product repositories or run models. Do not grant write permissions to this workflow.

[Collector](../scripts/nx_checks.py) queries the official GitHub REST endpoints for workflow runs filtered by revision and event, then the latest matching run number and attempt on the selected branch. Job records must match that attempt. Require successful completion of the whole run and each named job. A missing or skipped job, partial rerun without every required job, cancellation or pending status cannot pass. Rerun all jobs when a partial retry omits evidence. Duplicate job names, mixed revisions, fork provenance, redirects, unavailable API and incomplete pages fail verification. Maximum 20 workflows, 100 runs per query and 100 jobs per attempt. Check a fresh snapshot before acting. A newer run can start after collection.

## Reproduce in a clean checkout

Run Python 3.10+, Node.js and Git. No credentials needed for these offline checks.

~~~sh
python3 -m unittest discover -s tests -v
node tests/events.cjs
python3 scripts/nx_rehearse.py
~~~

For live checks supply the full SHA of a main push with an eligible run. Use GH_TOKEN only in a trusted environment, scoped to the target with Actions read access. Never put it in a file in Git. Commands below operate from Core root.

~~~sh
REV=$(git rev-parse HEAD)
python3 scripts/nx_checks.py registry/core-checks.json "$REV"
python3 scripts/nx_queue.py "$PRIVATE/core.sqlite" core main refresh "$REV" registry/core-checks.json
python3 scripts/nx_queue.py "$PRIVATE/core.sqlite" core main gate "$REV" --policy registry/core-checks.json
~~~

Set PRIVATE to an existing restricted directory outside Git. Refresh writes only the scoped SQLite history. Gate with a policy performs a fresh network read and appends changed check observations before evaluating separate content reviews. No policy means blocked. A job key combines workflow ID and exact name under project and component. History retains attempt identifiers. A passing rerun can supersede a failed observation on this path. Legacy job imports remain independent historical tasks. Do not mix legacy imports and live inventory in the same component without reviewing old failures. Exit 2 denotes unresolved evidence. Any other nonzero exit also prohibits reliance on the result. Exit 0 never authorizes deployment.

## Deterministic worker

Follow [queue setup](QUEUE.md) through assignment. In a trusted workspace before acceptance use the current assignment sequence in place of 10.

~~~sh
python3 scripts/nx_verify_packet.py "$PRIVATE/reviews.sqlite" demo api application-rollback 10 "$PRODUCT"
~~~

The worker reads the current assignment in read-only mode, checks the commit, recomputes one control from a bounded scan and checks the assignment again. It never runs commands from packets. Reproducing unknown means the same signal is still missing. Only a reviewer can evaluate sufficiency. This worker cannot authenticate a user, isolate a hostile checkout or dispatch a provider. Use a trusted complete checkout, a separately isolated runner and narrow access. `scripts/nx_worker.py` (D26) provides that runner for signed assignments: scrubbed environment, rlimits, timeout kill and no retry on denial; it is process isolation, not a hostile-code sandbox. Never treat this rehearsal as a native client evaluation.
