"""Explicit native worker scope; no inferred Git write permission."""
import json
import os
import re
from pathlib import PurePosixPath

NATIVE_FLOWS = frozenset(('documentation','engineering','transaction','mcp','security','database','triage'))
CODE_SUFFIXES = frozenset(('.py','.js','.jsx','.mjs','.cjs','.ts','.tsx','.java','.kt','.go','.rs','.rb','.php','.cs','.swift','.dart','.sql','.html','.css','.scss','.json','.md','.mdx','.toml','.yaml','.yml','.xml','.graphql','.gql','.vue','.svelte'))
FORBIDDEN_SEGMENTS = frozenset(('deploy','deployment','infra','infrastructure','secrets','credentials','node_modules','vendor','dist','build','generated'))
FORBIDDEN_NAMES = frozenset(('dockerfile','compose.yml','compose.yaml','docker-compose.yml','docker-compose.yaml','package.json','package-lock.json','pnpm-lock.yaml','yarn.lock','requirements.txt','pyproject.toml','poetry.lock','uv.lock','gemfile','gemfile.lock','cargo.toml','cargo.lock','go.mod','go.sum','composer.json','composer.lock','agents.md','claude.md','gemini.md','mcp.json','makefile','procfile'))

def safe_path(value):
    return (isinstance(value,str) and bool(value) and len(value)<=300
            and re.fullmatch(r'[A-Za-z0-9_ /.-]+',value) is not None
            and all(x and not x.startswith('.') for x in value.split('/'))
            and not PurePosixPath(value).is_absolute())

def code_roots(project, env=None):
    env=os.environ if env is None else env
    raw=json.loads(env.get('NX_EXECUTOR_CODE_ROOTS','{}'))
    if not isinstance(raw,dict):
        raise ValueError('Code roots must be a project-to-directory map')
    roots=raw.get(project,[])
    if not isinstance(roots,list) or len(roots)>30 or any(not safe_path(p) or any(x.casefold() in FORBIDDEN_SEGMENTS for x in p.split('/')) for p in roots):
        raise ValueError('Invalid explicit approved code directories')
    return tuple(roots)

def worker_flows(env, project):
    flows=json.loads(env.get('NX_WORKER_FLOWS','["documentation"]'))
    if not isinstance(flows,list) or not flows or any(not isinstance(f,str) or f not in NATIVE_FLOWS for f in flows) or len(set(flows))!=len(flows):
        raise ValueError('Invalid native nonvisual workflow selection')
    if any(f not in ('documentation','triage') for f in flows) and not code_roots(project,env):
        raise ValueError('Owner-approved code directories required for code workflows')
    return tuple(flows)

def code_allowed(path, roots):
    if not safe_path(path): return False
    p=PurePosixPath(path)
    return (any(path.startswith(root+'/') for root in roots)
            and p.suffix.lower() in CODE_SUFFIXES
            and not any(x.casefold() in FORBIDDEN_SEGMENTS for x in p.parts)
            and p.name.casefold() not in FORBIDDEN_NAMES
            and not any(word in p.name.casefold() for word in ('secret','credential','private-key','lockfile')))
