"""NX Engineering Core MCP server (operator surface, stdio transport).

Dependency-free JSON-RPC implementation of the Model Context Protocol for
local clients (Claude Code, Codex, Muse). Read tools are available by
default; the single write tool (manual task creation in the shared office
journal) requires NX_MCP_SCOPES to include "write" and a stable
idempotency key. No shell, database, credential or provider-execution
tools are exposed. See docs/MCP.md and standards/mcp.md.
"""
import json
import os
import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nx_office as office
from nx_console import catalog
from nx_team import plan

ROOT = Path(__file__).resolve().parents[1]
SCOPES = {s.strip() for s in os.getenv('NX_MCP_SCOPES', 'read').split(',') if s.strip()}
RESOURCES = {
    'nx://start-here': ('docs/START_HERE.md', 'Maintainer handoff and current next step'),
    'nx://release-queue': ('docs/RELEASE_QUEUE.md', '25-item release queue with owners and acceptance tests'),
    'nx://continuity': ('docs/CONTINUITY.md', 'Dated engineering handoff log'),
    'nx://project-record': ('docs/PROJECT_RECORD.md', 'Decision register D01-D24'),
    'nx://mcp-standard': ('standards/mcp.md', 'Agent interface standard'),
    'nx://coolify': ('docs/COOLIFY.md', 'VPS console deployment and recovery runbook'),
}
TOOLS = [
    dict(name='nx_status', scope='read', readOnly=True,
         description='Console health, deployed revision, central repo, linked project repos, MCP scopes and release-queue counts.',
         inputSchema=dict(type='object', properties={}, additionalProperties=False)),
    dict(name='nx_release_queue', scope='read', readOnly=True,
         description='Release queue items (NX01-NX25) with status, owner and next acceptance test. Optional status filter: Ready, Partial or Planned.',
         inputSchema=dict(type='object', properties=dict(
             status=dict(type='string', enum=['Ready', 'Partial', 'Planned'])), additionalProperties=False)),
    dict(name='nx_team_plan', scope='read', readOnly=True,
         description='Plan-only expert team for a project profile and workflow. Invokes no model and changes nothing.',
         inputSchema=dict(type='object', required=['profile', 'workflow'], properties=dict(
             profile=dict(type='string'), workflow=dict(type='string')), additionalProperties=False)),
    dict(name='nx_experts', scope='read', readOnly=True,
         description='Registered expert roles with titles. Role guides are available through the console catalog, not bulk-exported here.',
         inputSchema=dict(type='object', properties={}, additionalProperties=False)),
    dict(name='nx_tasks', scope='read', readOnly=True,
         description='Latest owner-console tasks from the shared office journal (NX_DB). Empty with a note when no journal is configured.',
         inputSchema=dict(type='object', properties=dict(
             limit=dict(type='integer', minimum=1, maximum=100)), additionalProperties=False)),
    dict(name='nx_task_create', scope='write', readOnly=False,
         description='Record a manual task in the shared office journal for an expert. Requires write scope and a stable idempotency_key; replaying the same key returns the original task. Does not execute code, call providers or approve anything.',
         inputSchema=dict(type='object', required=['project', 'expert', 'title', 'idempotency_key'], properties=dict(
             project=dict(type='string', maxLength=120), expert=dict(type='string'),
             title=dict(type='string', maxLength=120), note=dict(type='string', maxLength=300),
             idempotency_key=dict(type='string', pattern=r'^[A-Za-z0-9._-]{8,80}$')),
             additionalProperties=False)),
    dict(name='nx_orchestrate', scope='write', readOnly=False,
         description='Turn a service request into an expert pipeline: stages from the team plan for the project profile/flow, each expert briefed with repo, project context and skills; stage 1 opens, later stages open automatically as earlier stages complete. Requires write scope. Records and controls work; code execution stays with the assigned expert provider via branch+PR.',
         inputSchema=dict(type='object', required=['project', 'profile', 'flow', 'title'], properties=dict(
             project=dict(type='string', maxLength=120), profile=dict(type='string'),
             flow=dict(type='string'), title=dict(type='string', maxLength=120),
             note=dict(type='string', maxLength=300)), additionalProperties=False)),
]


def audit(tool, decision):
    print(json.dumps(dict(mcp_tool=tool, decision=decision, scopes=sorted(SCOPES))), file=sys.stderr, flush=True)


def call_tool(name, args):
    spec = next((t for t in TOOLS if t['name'] == name), None)
    if spec is None:
        raise ValueError('unknown tool')
    if spec['scope'] not in SCOPES:
        audit(name, 'denied-scope')
        raise PermissionError(f"tool requires '{spec['scope']}' scope; server scopes are {sorted(SCOPES)}")
    if not isinstance(args, dict):
        raise ValueError('arguments must be an object')
    audit(name, 'allowed')
    if name == 'nx_status':
        cfg = office.config()
        counts = {}
        for row in catalog()['plan']:
            counts[row[2]] = counts.get(row[2], 0) + 1
        return dict(health=office.health(), core_repo=cfg['core_repo'], core_url=cfg['core_url'],
                    projects=cfg['projects'], profiles=cfg['profiles'], mcp=cfg['mcp'], budgets=cfg.get('budgets', {}),
                    release_queue=counts, deployment_authorized=False)
    if name == 'nx_release_queue':
        rows = [dict(id=r[0], capability=r[1], status=r[2], owner=r[3], next=r[4]) for r in catalog()['plan']]
        if args.get('status'):
            rows = [r for r in rows if r['status'] == args['status']]
        return dict(items=rows)
    if name == 'nx_team_plan':
        return plan(args.get('profile', ''), args.get('workflow', ''))
    if name == 'nx_experts':
        return dict(experts=[dict(id=r['id'], title=r['title']) for r in catalog()['roles']])
    if name == 'nx_tasks':
        if not Path(office.DB).exists():
            return dict(tasks=[], note='No office journal at NX_DB; start the console or set NX_DB to its SQLite file.')
        limit = args.get('limit', 20)
        if not isinstance(limit, int) or not 1 <= limit <= 100:
            raise ValueError('limit must be an integer between 1 and 100')
        with closing(office.connect()) as db:
            return dict(tasks=office.latest_rows(db)[:limit])
    if name == 'nx_task_create':
        office.init()
        return office.write(dict(project=args.get('project'), expert=args.get('expert'),
                                 title=args.get('title'), note=args.get('note', ''),
                                 mode='manual', idem=args.get('idempotency_key')))
    if name == 'nx_orchestrate':
        office.init()
        return office.write(dict(project=args.get('project'), expert='technical-lead',
                                 title=args.get('title'), note=args.get('note', ''),
                                 mode='orchestrate', profile=args.get('profile'),
                                 flow=args.get('flow')))
    raise ValueError('unknown tool')


def handle(request):
    method = request.get('method', '')
    params = request.get('params') or {}
    if method == 'initialize':
        return dict(protocolVersion=params.get('protocolVersion', '2025-03-26'),
                    capabilities=dict(tools={}, resources={}, prompts={}),
                    serverInfo=dict(name='nx-engineering-core', version=office.health()['version']))
    if method == 'ping':
        return {}
    if method == 'tools/list':
        return dict(tools=[dict(name=t['name'], description=t['description'], inputSchema=t['inputSchema'],
                                annotations=dict(readOnlyHint=t['readOnly'], destructiveHint=False,
                                                 idempotentHint=t['readOnly'] or t['name'] == 'nx_task_create'))
                           for t in TOOLS if t['scope'] in SCOPES])
    if method == 'tools/call':
        try:
            result = call_tool(params.get('name', ''), params.get('arguments') or {})
            return dict(content=[dict(type='text', text=json.dumps(result, ensure_ascii=False))],
                        structuredContent=result, isError=False)
        except (ValueError, PermissionError, KeyError) as error:
            return dict(content=[dict(type='text', text=str(error))], isError=True)
    if method == 'resources/list':
        return dict(resources=[dict(uri=uri, name=uri, description=desc, mimeType='text/markdown')
                               for uri, (_, desc) in RESOURCES.items()])
    if method == 'resources/read':
        uri = params.get('uri', '')
        if uri not in RESOURCES:
            raise ValueError('unknown resource')
        text = (ROOT / RESOURCES[uri][0]).read_text()[:60000]
        return dict(contents=[dict(uri=uri, mimeType='text/markdown', text=text)])
    if method == 'prompts/list':
        return dict(prompts=[dict(name='nx_continue', description='Continue NX Engineering Core from the written handoff',
                                  arguments=[dict(name='goal', description='Bounded goal for this session', required=False)])])
    if method == 'prompts/get':
        goal = (params.get('arguments') or {}).get('goal', 'the next documented step')
        return dict(messages=[dict(role='user', content=dict(type='text', text=(
            'Read AGENTS.md and docs/START_HERE.md from the current checkout. Inspect the decision '
            'record, changelog, open work and relevant code. Continue with ' + goal + '. Follow the '
            'approved decisions and priorities, do not rebuild existing components without justification, '
            'run the tests, and update the documentation, decision record and work status so any other '
            'AI provider can resume. Report missing access and unrun checks.')))])
    raise ValueError('method not found: ' + method)


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except ValueError:
            continue
        if 'id' not in request:  # notification, e.g. notifications/initialized
            continue
        try:
            response = dict(jsonrpc='2.0', id=request['id'], result=handle(request))
        except ValueError as error:
            code = -32601 if 'method not found' in str(error) else -32602
            response = dict(jsonrpc='2.0', id=request['id'], error=dict(code=code, message=str(error)))
        print(json.dumps(response, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
