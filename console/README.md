# Private console handoff
**Current target is the [self-hosted Coolify build](../docs/COOLIFY.md) (decision D23). The deployed owner console runs `scripts/nx_office.py` with the `console/vps` React UI, session login, SQLite journal on the persistent `/data` volume and SSE event updates. Verify the deployed source commit through `GET /health` (`revision` field); `unknown` means the build did not record it. The notes below describe the previous hosted prototype only and are kept for provenance. Restore the historical revision for the legacy server; do not rebuild it as the current target.**


The owner-only NX Engineering Office deploy uses a separate managed Vinext project, source revision c097db3229bfb395e29f1afb7432d753faee25d9. This folder mirrors the custom application layer for portability. It excludes deployment identity, credentials, account details, private data and managed starter code. The public repository does not grant access to the private deployment.

## Rebuild

1. In an authorized workspace open the private source checkout or prepare the Vinext starter with Drizzle, D1 binding DB, React and lucide-react. Preserve the trusted server-side identity adapter in app/chatgpt-auth.ts and db/index.ts. Outside that environment supply verified authentication and server-side user scoping. Never trust identity headers from direct clients.
2. Copy console/app and console/db contents into the matching starter folders. From Core run python3 scripts/nx_console.py and redirect stdout into the private checkout at app/catalog.json. Verify role and roadmap ordering against Arabic labels in page.tsx before publishing. The snapshot is compiled at build time. There is no direct synchronization.
3. Generate and inspect migrations for fresh deployments. events.sql is the reference schema for tests. Do not reapply an existing migration. Run TypeScript checks and build. Verify the private audience before publishing.
4. Exercise creation, open to review to done, blocked to open, stale edits, reloading across devices and separate owner isolation. Verify unsigned requests are denied. Record results privately. Roll back to the previous reviewed source build while preserving compatible migrations. Restore exercises remain pending.

## Scope

Seven RTL views expose the team, roles, project-filtered tasks, history, knowledge index, office and release queue. The office shows manual assignments. Decisions are operator records. A downloaded brief is informational and cannot authorize work or satisfy the CLI packet protocol. No automatic GitHub import, model execution, external sharing or production approval. The D1 task journal is separate from private SQLite review history. Do not enter customer data, credentials, logs or regulated material.

Verified at handoff: TypeScript, build, migration in local preview, navigation and release detail, private publish and access gate. Authenticated API writes and multi-device recovery remain unverified. Next test these with synthetic owner-only records before any real data. Then replace ordered labels with keyed translations and implement audited synchronization.
