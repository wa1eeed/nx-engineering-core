# Independent execution and evidence engine — D77
Status: implementation candidate; local automated fixtures do not prove live provider performance.
Owner intent: one outcome sentence, automatic expert assignment, project-local context and
identity, improvement without regression, independent review, no model API keys or budget
requirements. Freeze appearance changes to Core while repairing the execution chain.

## Runtime contract

New managed service requests default to quality version 1. The project-intelligence
workflow is read-only (technical lead only, even if the description mentions design).
Existing task history remains unchanged and must not be interpreted as quality verified.
The strict claim snapshot includes a binding D77 scope override: Core-office light
AffectUI/no-navy preferences do not override a product identity; visual-only checks
do not apply to nonvisual tasks; no self-review disclosure substitutes for strict
independence. The older role guide text is retained for history.
`NX_QUALITY_PROJECTS` defaults to `*`; an explicit subset selects new strict requests for
a staged migration; an empty value is legacy-only and used by historical fixtures.
Changing this setting never downgrades an existing strict request.

- One named, owner-classified MCP connector assembles a single lease at a time. Multiple
  read/advisory experts within a stage may run concurrently; writing remains serialized
  per canonical repository, including aliases. A blocked lease requires reconciliation.
- Writers (frontend, backend, documentation) report actual changed paths and base/full
  candidate commit. Advisors and reviewers report the same pinned revision. All reviews
  follow all writes; the final code reviewer follows the peer reviews.
- The owner classifies connector family and capability in settings. Muse is excluded
  from strict execution; an independently registered family must review every contributing
  writer family. Different tokens of the same family do not qualify. Classification is
  trusted owner configuration, not cryptographic proof of the model used.
- The final result requires authenticated GitHub webhook evidence for required workflows
  and an open PR in the exact repo at the exact candidate SHA. For visual tasks, it also
  requires a separately authenticated browser collection against that SHA and baseline.
  The technical lead pins actual affected route paths in `visual_routes` before writing;
  the collector must cover precisely those routes and any explicit target URL.
  Provider text and static CSS/component names alone do not satisfy these gates.
- Independent final reviewer can block and specify writer task and reason for rework.
  A bounded two-rework loop reopens that writer and downstream stages, preserves the
  original baseline and prior author identities, and requires fresh candidate evidence.
  History remains append-only. Lost leases never automatically repeat external writes.
- Shared knowledge proposals from new strict pipelines cannot be accepted until parent
  quality verification exists and the proposal is from the current attempt. Rework
  dismisses superseded pending proposals. Approval permits a central PR, not distribution
  or deployment. Product implementation docs and change logs belong in product Git;
  shared standards/skills belong in Core via owner-approved scope. Runtime records remain
  in private office storage; no private product facts belong in this public repository.
- Strict results and rework metrics measure observed pipeline outcomes, not model
  intelligence or proof of improved future performance. Evidence from actual work and
  actual provider comparison remain required before calling the experts calibrated.

## Provisioning: no model API secrets

Retain the named /data volume. Back up SQLite before upgrade. Configure the worker(s)
on dedicated private hosts using existing authorized provider sessions (see
[Executor runtime](EXECUTOR_RUNTIME.md)). A connector token is not a worker.
Use fresh named tokens and classify each provider in settings; publish no credentials.
At least one execution family and one separate review family must actually poll.
The generic MCP runner supports approved project filters, background polling, leases,
progress, structured acceptance and change-set handoff. The bundled native Codex
intake adapter is read-only. A second bounded adapter supports a documentation-only
Codex author and Claude subscription reviewer on separate private workers. A vetted
provider adapter for general implementation/review (or external interactive MCP client) is still required;
automatic launch from a registered session token is not supported.

Set `NX_GITHUB_WEBHOOK_SECRET` to a private secret and configure authorized GitHub
webhooks to the office's `/webhooks/github` for workflow_run and pull_request events.
Set `NX_QUALITY_WORKFLOWS` to JSON mapping lowercase owner/repo to exact owner-required
CI workflow names, e.g. `{"owner/product":["CI","Browser acceptance"]}`. Configure
branch protection and required checks in GitHub separately; the Core gate does not
prevent a GitHub user from bypassing it or automatically merge or deploy anything.
The final reviewer waits for receipts before claiming; failed or missing evidence is
not green and the office remains awaiting evidence or reconciliation. The gate is an
observation at review completion, not a perpetual check of later PR state.

## Browser evidence

On a separate trusted private verifier with Python Playwright and Chromium, configure
a secret `NX_QUALITY_COLLECTOR_SECRET` (at least 32 characters) shared with the office,
never with the implementing model. Prepare authorized baseline and candidate preview
origins exposing exact Git SHA as JSON `{"revision":"40-hex-sha"}` at /health.
Use synthetic test data, never production customer data. Prepare a private manifest
with pipeline, repository, base_revision, revision, baseline_origin, candidate_origin,
and explicit routes (no credentials or queries). Run:

```sh
python3 scripts/nx_visual_probe.py --manifest /private/manifest.json \
  --artifacts /private/unique-evidence-directory --office https://your-office
```

The collector opens actual routes at 390 and 1440 px, checks route and build revision,
captures before/after screenshots and rejects overflow, contrast problems, unknown
contrast and page errors. The office receives signed hashes and metrics; retain
screenshots privately for independent reviewer inspection. This conservative solid-
background probe is not complete WCAG conformance or aesthetic judgment. Authenticated
surfaces, gradient/complex surfaces, mobile native apps and interaction-specific
regression suites need further collector support. Never substitute a public mock for
a private application screen. An unsupported surface must stay blocked rather than
invent evidence. The verifier is an explicitly configured tool, not yet an automatic
preview provisioning service.

## Release and continuation

Run Python unit/contract tests, JS event tests, documentation validation, Core rehearsal,
VPS bundle build, Docker smoke and real browser checks. The browser collector fixture
must detect an intentionally invisible and overflowing element. Test real authorized
project CI webhooks and independently signed visual evidence as part of actual
authorized work. D78 replaces a separate pilot repository and holdout release gate
with continuous evaluation during real project tasks. Record branch, PR, exact CI
IDs, verification, baseline and regression evidence for each request. No product
repository changes or deployments in this Core repair. Do not promote old records
or call the 21 role definitions 21 independently running agents. See [activation](STAGING_PILOT.md).
