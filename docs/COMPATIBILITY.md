# Compatibility matrix (implementation target, not a conformance certification)

| Tool | Project instructions | Skills we generate | Role adapter |
|---|---|---|---|
| OpenAI Codex | AGENTS.md | .agents/skills/<name>/SKILL.md | portable .nx/roles; request roles explicitly; native custom agent config version-dependent |
| Anthropic Claude Code | CLAUDE.md importing AGENTS.md | .claude/skills/<name>/SKILL.md | .claude/agents/*.md |
| Meta Muse Code | AGENTS.md in trusted workspace | .agents/skills/<name>/SKILL.md | .agents/agents/*.md |
| Other agent | explicitly read AGENTS.md and .nx | read skill files or configure supported locations | role descriptions, no automatic discovery assumed |

The installer writes no MCP endpoint config, permission grants, model pins or hooks. Select and review those per tool/installation and project; secret values belong outside Git. Some tools discover skills only after session restart or workspace trust. A chat interface without working-tree access does not automatically load these files.

Official references:
- https://agents.md/
- https://agentskills.io/home
- https://learn.chatgpt.com/guides/best-practices
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/sub-agents
- https://dev.meta.ai/docs/muse-code/configuration
- https://dev.meta.ai/docs/muse-code/extending
- https://dev.meta.ai/docs/muse-code/agents

Test each installed client/version in the IBP pilot. Ask it to locate the NX policy, enumerate named skills, apply a selected skill to synthetic data, and report files read and checks run. Verify actual evidence and keep native config differences isolated.
