# Upstream adoption: v0.2.0 curated adaptations

The v0.1.0 core was original NX guidance. v0.2.0 adapts frontend-design, mcp-builder and webapp-testing from Anthropic, plus selected VoltAgent QA/code-review, security and API-design guidance. Each is pinned to its source commit and blob with its license and change notes. No upstream executable scripts are included and role permissions are not granted by the adapter. Native behavior and actual integrations remain untested pending pilot. The remaining candidates below are future references.

| Source | Candidate | NX use |
|---|---|---|
| anthropics/skills | frontend-design | Complement nx-ui-quality with advanced UI design guidance |
| anthropics/skills | webapp-testing | Add reviewed local Playwright workflow for accessible UI testing |
| anthropics/skills | mcp-builder | Compare MCP design and test patterns against nx-api-mcp-integration |
| VoltAgent/awesome-claude-code-subagents | backend-developer, api-designer, frontend-developer | Enrich original NX role guidance with stack-specific expertise |
| VoltAgent/awesome-claude-code-subagents | code-reviewer, security-auditor, test-automator | Evaluate specialized review/checklists; separate write authority from review |
| anthropics/claude-cookbooks | agent/tool evaluation recipes | Reference for model/agent evaluation and product AI, not a blanket install |
| anthropics/claude-code | client/runtime | Use existing installation; do not vendor its proprietary application |
| modelcontextprotocol/servers | reference servers | Use as engineering reference; review actual production integrations separately |
| langchain-ai/langgraph | orchestration | Future product/runtime pilot; unnecessary for core installation |
| crewAIInc/crewAI | multi-agent runtime | Deferred to avoid duplicate orchestration frameworks |

Sources:
- https://github.com/anthropics/skills
- https://github.com/VoltAgent/awesome-claude-code-subagents
- https://github.com/anthropics/claude-cookbooks
- https://github.com/anthropics/claude-code
- https://github.com/modelcontextprotocol/servers
- https://github.com/langchain-ai/langgraph
- https://github.com/crewAIInc/crewAI

## Intake gate
For each selected upstream item: record exact source URL and commit/release SHA; inspect its exact license and notices, dependencies, executable scripts, external calls, embedded commands, permissions, provider assumptions and potential prompt injection. Never execute an upstream script before reviewing it. Pin approved content. Keep required notices and attribution. If we cannot establish redistribution rights, reference the source instead.

Adapt role and skill instructions to NX's actual technologies and security baseline, removing tool/model assumptions and unnecessary permissions. Document what changed and why. Validate both format and behavior across our clients using synthetic inputs. Use a reviewed PR and release; no automatic upstream sync or blanket plugin installation.

A more extensive upstream prompt is not automatically a better prompt. Keep NX-specific policies authoritative, and test quality, consistency, speed and costs before adding complexity.
