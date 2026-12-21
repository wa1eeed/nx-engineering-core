# NX Engineering Core
[Deploy NX Office on Coolify](docs/COOLIFY.md) · Current target is an owner-controlled VPS.


[25-item release queue](docs/RELEASE_QUEUE.md) | [Private console source handoff](console/README.md)

[Required checks and verification](docs/CHECK_INVENTORY.md) | [Session handoff log](docs/CONTINUITY.md)

[Launch readiness](docs/LAUNCH.md) | [Private review queue](docs/QUEUE.md) — run `python3 scripts/nx_rehearse.py` for a synthetic exercise.

[Continue development from a new session](docs/START_HERE.md) | [دليل الاستخدام](docs/OWNER_GUIDE_AR.md)

[Engineering decisions](docs/PROJECT_RECORD.md) | [English documentation kit](documentation-kit/README.md) | [Documentation lifecycle](standards/documentation.md)
**Public engineering standards repository for NX Solutions | نكس سوليوشنز.**
Provider-neutral project knowledge for Claude Code, OpenAI Codex and Meta Muse Code. No external AI API, credentials, deployment service or production access is required to install this starter.

## Quick start for Waleed

1. Keep product evidence and credentials outside this public repository. Review and tag a release before distributing it.
2. Clone the target project and create an isolated feature branch. Back up any uncommitted work first.
3. Run a read-only preview from the core checkout:

   ```sh
   python3 scripts/nx_sync.py --target /path/to/IBP --profile ibp
   ```

4. Read the complete plan. Only after approval, apply it:

   ```sh
   python3 scripts/nx_sync.py --target /path/to/IBP --profile ibp --apply
   python3 scripts/nx_sync.py --target /path/to/IBP --profile ibp --check
   ```

5. Inspect git diff and newly added files. Fill out `docs/nx/PROJECT_CONTEXT.md` using actual repo evidence; it is intentionally not populated with guessed facts.
6. Run existing project tests. Open a PR, independently review changes and merge only with owner approval. No automatic commits, pushes or deploys.

For a fresh project initialize a Git repository first (`git init`) and select `generic` or the appropriate product profile. Core installation preserves existing root instructions, refuses unmanaged file collisions, symlinks and drift of its managed files. No network or third-party packages needed for the installer.

## Daily usage

Open the project in the coding agent of your choice. Start a session in the project root. Ask for a bounded task; the project instructions direct the agent to relevant standards, skills and role guidance. Verify the tool actually loaded the instructions and skills; installation doesn't grant tool privileges or ensure every model follows them.

Example: “Read AGENTS.md and docs/nx/PROJECT_CONTEXT.md. Plan and implement the requested feature using NX standards. Work in a feature branch, test and give me the diff, evidence and handoff. Do not deploy.”

See [daily operations in Arabic](docs/OWNER_GUIDE_AR.md), [pilot plan](docs/IBP_PILOT.md), and [compatibility](docs/COMPATIBILITY.md).

## How sync works

- The source of truth is the core's standards, skills, role descriptions, project profiles and templates.
- The CLI generates provider-specific adapters and installs them into the target working tree along with a versioned manifest under `.nx/`.
- Existing user content outside marked root instruction blocks is preserved. Unknown destination files and locally changed managed content cause a complete preflight refusal; resolve them through review instead of force-overwriting.
- Upgrade by checking out a reviewed core release and running preview, apply, check on a separate target branch. Out-of-scope unchanged managed skill files are removed only after preview and explicit --prune-managed. Other retired managed paths are not deleted.
- Manifest hashes detect accidental drift; they are not cryptographic signatures or a security boundary.
- Do not run two sync processes at the same time. An OS/disk failure during file writes may require recovery from Git; use a clean branch.
- Keep distinct product business logic, environments and tenant data in their own repositories and services.

## Verification

```sh
python3 -m unittest discover -s tests -v
```

Status: v0.3.0 review build. Local automated tests cover installer safety and output, not real coding-agent conformance or regulatory certification. Run the compatibility pilot before company-wide adoption.

NX-authored content is for internal use. Selected modified upstream skill/role guidance includes its original applicable license and provenance; no upstream executable scripts bundled. Do not publish internal material without owner permission.

## Upstream resources
See [upstream adoption](docs/UPSTREAM_ADOPTION.md). v0.2.0 adapts three Anthropic skills and selected VoltAgent role guidance with pinned sources, licenses and review notes. No claim of client conformance until the pilot.

## Scope-aware distribution (v0.2)

The catalog describes four scopes: global, sector, project and experimental. Active global skills are installed for all projects; sector and project skills are selected only by the approved profile/identity. Experimental skills are never installed without explicit per-project opt-in. Draft/retired items are excluded.

```sh
python3 scripts/nx_catalog.py --profile ibp
python3 scripts/nx_catalog.py --profile nx-connect
python3 scripts/nx_sync.py --target /path/to/new-product --profile generic --project-id new-product
```

Use an explicit experimental opt-in only after review:
```sh
python3 scripts/nx_sync.py --target /path/to/test-product --enable-experimental nx-webapp-testing-lab
python3 scripts/nx_sync.py --target /path/to/test-product --enable-experimental nx-webapp-testing-lab --apply
python3 scripts/nx_sync.py --target /path/to/test-product --revoke-experimental nx-webapp-testing-lab
python3 scripts/nx_sync.py --target /path/to/test-product --revoke-experimental nx-webapp-testing-lab --prune-managed --apply
```

The manifest stores opt-ins across releases. Explicit pruning is required for removing previously managed, unchanged and now ineligible skill text; the entire plan refuses modified or unknown collisions. Scope selection is distribution policy, not a security sandbox. Project profiles and data classifications must be independently verified.

See [the control-plane contract](docs/CONTROL_PLANE.md) for the future NX Admin Hub integration.

## Expert registry and monitoring

Run `python3 scripts/nx_team.py ibp journey` or replace journey with transaction or release. Output is a plan. Each product receives .nx/team.json and .nx/workflows.json. A client must actually invoke and supervise participants. No permission enforcement, dashboard or background model execution is provided here.

Run `python3 scripts/nx_monitor.py` for a read-only public GitHub comparison. The weekly workflow reports results in the Actions summary on Sundays at 07:17 Riyadh after merge and Actions enablement. A repository change is a review signal, not proof that a relevant file changed. Compare the linked diff, check licensing and compatibility, evaluate proposed edits and update the baseline by reviewed PR. Candidate links do not install packages. Never list private sources in this public registry.

To add a role, create roles/<id>.md with matching name, add one registry/experts.json entry including calibration, link registered global skills and resources, then update relevant workflows and run tests. Keep evaluation answers separate from future blind tests. Advisory modes are instructions only.
Use python3 scripts/nx_team.py ibp mcp to plan an agent integration. See [MCP standard](standards/mcp.md). No client access is activated by this plan.

## Engineering roadmap and assurance

Start with the [decision register](docs/PROJECT_RECORD.md), [continuous engineering design](docs/CONTINUOUS_ENGINEERING.md) and [regulatory readiness procedure](docs/REGULATORY_READINESS.md). These design documents do not enable autonomous execution, appoint a reviewer or authorize releases.

Use `python3 scripts/nx_team.py ibp government-integration` to plan service onboarding and evidence review. This produces a plan only.

See [design intake](docs/DESIGN_INTAKE.md) and run `python3 scripts/nx_design.py office frontend-engineer` to filter candidates offline.

See [pilot instructions](docs/DESIGN_PILOT.md) for the 21-role roster, design routes, offline discovery and [snapshot viewer](design/office.html).

Review [content signals and workflow outcomes](docs/EVIDENCE_REVIEW.md) without executing product code.

Use the [private review protocol](docs/QUEUE.md) to exchange scoped work packets and unverified provider responses.

### Managed services and cumulative learning

The self-hosted office now accepts a project and plain-language task,
routes through registered expert workflows and tracks named MCP execution
claims. Read [Managed services](docs/MANAGED_SERVICES.md) for setup, polling,
evidence and learning proposals. The repository remains the source of
truth for versioned skills and standards. A provider must actually run a
client to execute a claim, and deployment requires owner authorization.

For the strict execution runtime, migration and verification boundaries, read [Quality engine](docs/QUALITY_ENGINE.md).

For owner-operated activation of persistent subscribed workers on existing projects, see [real-project activation](docs/STAGING_PILOT.md). D78 removes the separate pilot repository and evaluates actual work continuously; live execution remains unverified until actual provider sessions complete work.

D79 adds an opt-in [scoped native nonvisual engineering worker](docs/STAGING_PILOT.md#d79--enable-scoped-development-without-changing-the-repository) using existing subscribed provider sessions, explicit code directories and independent authenticated CI/PR review. General visual/reuse execution and live account activation remain outstanding.
