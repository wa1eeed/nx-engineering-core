"""Dedicated private native worker startup; no claim until preflight passes.

Run on the VPS as a dedicated unprivileged user, not a production service account.
This is not a model API integration. It launches the existing local subscriptions.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from nx_codex_intake import config, git
from nx_mcp_runner import Client
from nx_native_scope import worker_flows

ROOT=Path(__file__).resolve().parents[1]


def settings(env):
    mapping=config()
    if len(mapping)!=1:
        raise ValueError('Exactly one authorized existing project is required per worker')
    project,repo=next(iter(mapping.items()))
    family=env.get('NX_WORKER_FAMILY')
    revision=env.get('NX_EXPECTED_OFFICE_REVISION','')
    endpoint=env.get('NX_MCP_ENDPOINT','')
    if family not in ('codex','claude') or not re.fullmatch(r'[a-f0-9]{40}',revision):
        raise ValueError('Configure worker family and exact office Git SHA')
    if not endpoint.startswith('https://'):
        raise ValueError('Worker requires an approved HTTPS office endpoint')
    return project,repo,family,revision,endpoint


def start(check_only=False):
    if os.geteuid()==0:
        raise ValueError('Refusing to run worker as root')
    project,repo,family,revision,endpoint=settings(os.environ)
    if git('rev-parse','HEAD',cwd=ROOT)!=revision or git('status','--porcelain','--untracked-files=no',cwd=ROOT):
        raise ValueError('Worker checkout does not match the clean deployed office revision')
    client=Client(endpoint,os.environ.get('NX_MCP_TOKEN'))
    flows=worker_flows(os.environ,project)
    params=dict(project=project,repo=repo,family=family,revision=revision)
    if flows!=('documentation',): params['flows']=list(flows)
    report=client.call('nx_worker_preflight',params)
    if not report.get('ready') or any(report.get(k)!=v for k,v in dict(project=project,repo=repo,family=family,revision=revision,flow='documentation').items()):
        raise ValueError('Unexpected office preflight response')
    if flows!=('documentation',) and report.get('flows')!=list(flows):
        raise ValueError('Office does not support requested workflows')
    clean={k:v for k,v in os.environ.items() if k not in ('NX_MCP_TOKEN','NX_PASSWORD','NX_EMAIL','NX_SESSION_SECRET','NX_GITHUB_WEBHOOK_SECRET','NX_QUALITY_COLLECTOR_SECRET')}
    adapter=[sys.executable,str(ROOT/'scripts/nx_documentation_worker.py'),'--family',family]
    subprocess.run([*adapter,'--check',project],cwd=ROOT,env=clean,check=True,timeout=120)
    print('Office configuration and local subscription/Git preflight passed. No model run or CI delivery verified.',flush=True)
    if not check_only:
        os.chdir(ROOT)
        os.execv(sys.executable,[sys.executable,str(ROOT/'scripts/nx_mcp_runner.py'),'--endpoint',endpoint,'--project',project,*[arg for flow in flows for arg in ('--flow',flow)],'--strict-only','--review-ci','--expected-office-revision',revision,'--',*adapter])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Validate only; never claim work')
    args=parser.parse_args()
    try: start(args.check)
    except (ValueError,KeyError,OSError,RuntimeError,subprocess.SubprocessError):
        raise SystemExit('Worker startup stopped before polling. Check office build SHA, exact project, connector classification, webhook config, and subscription/Git access privately.')


if __name__=='__main__': main()
