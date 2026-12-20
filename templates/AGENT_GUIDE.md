# NX shared engineering instructions
Use this guide for every task. First read docs/nx/PROJECT_CONTEXT.md and the relevant existing repository docs and code. Unknowns must be verified; do not assume the product profile is the actual implementation.
- Follow .nx/standards/engineering.md, security.md, quality.md, delivery.md and architecture.md. Resolve conflicts between local conventions and mandatory NX safeguards with the owner before acting.
- Choose a relevant skill from .agents/skills/ (or .claude/skills/ in Claude). Read its SKILL.md if the client does not automatically activate it. Do not load all skills needlessly.
- Use .nx/roles/ for specialized guidance when needed. Only delegate if the client supports it and the task scope permits; otherwise use the role as a checklist. Each worker must have narrow permissions.
- Plan against actual code, use an isolated branch, run relevant tests, record evidence and handoff using .nx/templates/HANDOFF.md. Never declare success without verification.
- Do not modify these generated files manually. Request changes to the shared core; project-specific facts belong in docs/nx/PROJECT_CONTEXT.md and local instructions.
- Do not access production or deploy, move money, publish, alter sensitive policies or transfer restricted data unless separately authorized for that precise operation.
