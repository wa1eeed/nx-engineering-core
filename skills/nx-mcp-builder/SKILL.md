---
name: nx-mcp-builder
description: Design and test MCP servers and capability tools for NX integrations, with scoped access and evidence-driven evaluation.
license: Apache-2.0
---

# NX MCP builder — adapted from Anthropic mcp-builder
Use the existing project stack, shared business APIs and authorized integrations. Read NX engineering, architecture and security policies.

## Plan
- Verify current protocol and SDK documentation; choose transport and language based on the existing system. Check the client versions and deployment constraints rather than assuming a latest SDK.
- Define the user workflows, tool names, schemas, auth scopes, tenant identity, output budgets, pagination and error handling. Balance composable basic operations with intentional workflow tools. Expose only authorized capabilities.
- For writes document idempotency, side effects, approval boundaries, deduplication, reconciliation and audit. Do not expose production SQL, unrestricted shell or sensitive data.

## Build
- Reuse existing shared service client/auth and validation. Define constrained input schemas, stable typed/structured outputs where supported, meaningful tool descriptions, timeouts, bounded retries and safe error messages.
- Mark read-only, destructive, idempotent and external tools accurately where supported; enforce safety server-side, not merely in annotations.
- Use reviewed dependencies and sandbox credentials; no automatic migration, unpinned package execution or privilege expansion.

## Verify
- Test registration, schema errors, access denial, cross-tenant requests, quotas, pagination and duplicate mutations with mocks or approved sandbox accounts. Verify real effects separately; never retry unknown payment state blindly.
- Define realistic independent read-only evaluation tasks with answer ground truth. Record exact checks, failures and quality/cost where measurable. Treat untested integration paths as unknown.

Changes from upstream: removed framework version mandates, installation commands, fixed evaluation count and references to unbundled scripts; added NX security, multi-tenancy, provider-adapter and financial-control requirements. See LICENSE.txt and UPSTREAM.md.
