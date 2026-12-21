"""Owner-operated one-time native worker setup compatible with deployed D79+.

Run as a dedicated non-root Linux account. No software installation, model API
keys, credential collection over chat, project mutation, or server access grant.
The provider and GitHub account must already be authenticated in this account.
"""
import argparse
import getpass
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

UNIT = 'nx-documentation-pilot.service'
FLOWS = ('documentation','engineering','transaction','mcp','security','database','triage')

def config_values(project, repo, family, endpoint, revision, flows, roots, token):
    u=urlsplit(endpoint)
    if u.scheme!='https' or not u.hostname or u.path!='/mcp' or u.username or u.password or u.query or u.fragment:
        raise ValueError('Use the office HTTPS /mcp endpoint')
    for value,pattern,label in (
        (project,r'[a-z0-9][a-z0-9-]{0,59}','project ID'),
        (repo,r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+','repository'),
        (revision,r'[a-f0-9]{40}','commit SHA'),
        (token,r'nxmcp_[A-Za-z0-9_-]{40,100}','named MCP token')):
        if not re.fullmatch(pattern,value): raise ValueError('Invalid '+label)
    if family not in ('codex','claude') or not flows or any(f not in FLOWS for f in flows) or len(set(flows))!=len(flows):
        raise ValueError('Invalid provider or workflow selection')
    if any(f not in ('documentation','triage') for f in flows) and not roots:
        raise ValueError('Code workflow requires explicitly approved source/test roots')
    if any(not re.fullmatch(r'[A-Za-z0-9_ /.-]+',p) or any(not x or x.startswith('.') for x in p.split('/')) for p in roots):
        raise ValueError('Invalid approved root')
    return dict(NX_MCP_ENDPOINT=endpoint,NX_MCP_TOKEN=token,
                NX_EXECUTOR_PROJECTS=json.dumps({project:repo},separators=(',',':')),
                NX_WORKER_FAMILY=family,NX_EXPECTED_OFFICE_REVISION=revision,
                NX_WORKER_FLOWS=json.dumps(flows,separators=(',',':')),
                NX_EXECUTOR_CODE_ROOTS=json.dumps({project:roots},separators=(',',':')))

def private_write(path, data):
    # No overwrite, symlink follow or world-readable credentials, even on retry.
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if path.parent.is_symlink() or path.parent.stat().st_uid!=os.getuid():
        raise ValueError('Configuration directory must be privately owned')
    if stat.S_IMODE(path.parent.stat().st_mode)&0o022:
        raise ValueError('Configuration directory is group/world-writable')
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w') as f: f.write(data)

def env_file(values):
    # Validate all values before serialization; systemd EnvironmentFile single
    # quotes retain JSON literally, without shell expansion.
    if any(any(c in v for c in ("'",'\n','\r','\x00')) for v in values.values()):
        raise ValueError('Invalid environment value')
    return ''.join(f"{k}='{v}'\n" for k,v in values.items())

def run(args, token=None):
    if os.geteuid()==0: raise ValueError('Use a dedicated unprivileged worker account, not root')
    home=Path.home()
    checkout=home/'nx-engineering-core'
    launcher=checkout/'scripts/nx_pilot_worker.py'
    unit_source=checkout/'deployment/executor'/UNIT
    if not launcher.is_file() or not unit_source.is_file():
        raise ValueError('Clone the reviewed Core into ~/nx-engineering-core first')
    env_path=home/'.config/nx-executor/documentation.env'
    unit_path=home/'.config/systemd/user'/UNIT
    # Never overwrite an active setup. An operator can retain old config and
    # reconcile manually before explicitly replacing it.
    if env_path.exists() or env_path.is_symlink() or unit_path.exists() or unit_path.is_symlink():
        raise ValueError('Existing configuration detected; reconcile and preserve it before running initial setup')
    path=f'{home}/.local/bin:{home}/.npm-global/bin:/usr/local/bin:/usr/bin:/bin'
    if not all(shutil.which(x,path=path) for x in ('git','gh',args.family,'systemctl')):
        raise ValueError('Install official Git, GitHub CLI, provider CLI and systemd in the dedicated account')
    base_env={k:v for k,v in os.environ.items() if k in ('HOME','USER','LOGNAME','LANG','LC_ALL','XDG_RUNTIME_DIR','DBUS_SESSION_BUS_ADDRESS','SSL_CERT_FILE','SSL_CERT_DIR')}
    base_env['PATH']=path
    if not subprocess.run(['systemctl','--user','show-environment'],env=base_env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
        raise ValueError('User systemd manager unavailable; enable linger and enter the dedicated account')
    if token is None:
        if not sys.stdin.isatty(): raise ValueError('Use an interactive private terminal to enter the MCP token')
        token=getpass.getpass('Fresh named MCP token (hidden, never paste it in chat): ')
    values=config_values(args.project,args.repo,args.family,args.endpoint,args.revision,args.flow or ['documentation'],args.code_root,token)
    data=env_file(values)
    # Actual deployed office revision, connector classification, CI setup,
    # provider login, Git access and the checkout are checked before writing.
    subprocess.run([sys.executable,str(launcher),'--check'],cwd=checkout,env={**base_env,**values},check=True,timeout=180)
    unit=unit_source.read_text()
    if 'Environment=PYTHONUNBUFFERED=1' not in unit: raise ValueError('Unexpected worker service template')
    unit=unit.replace('Environment=PYTHONUNBUFFERED=1','Environment=PYTHONUNBUFFERED=1\nEnvironment=PATH=%h/.local/bin:%h/.npm-global/bin:/usr/local/bin:/usr/bin:/bin')
    private_write(env_path,data)
    private_write(unit_path,unit)
    subprocess.run(['systemctl','--user','daemon-reload'],env=base_env,check=True)
    print('Worker configuration and non-claiming preflight passed. No model task or webhook delivery proven.')
    if args.start:
        subprocess.run(['systemctl','--user','enable','--now',UNIT],env=base_env,check=True)
        subprocess.run(['systemctl','--user','is-active',UNIT],env=base_env,check=True)
        print('Worker process started. Confirm recent polling in the office; verify genuine work separately.')
    else:
        print('Configured but not started. Start explicitly with: systemctl --user enable --now '+UNIT)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('project','repo','endpoint','revision'): p.add_argument('--'+key,required=True)
    p.add_argument('--family',choices=('codex','claude'),required=True)
    p.add_argument('--flow',choices=FLOWS,action='append')
    p.add_argument('--code-root',action='append',default=[])
    p.add_argument('--start',action='store_true',help='Start polling only after successful preflight')
    try: run(p.parse_args())
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        # Do not echo subprocess exception/environment or hidden token.
        message=str(exc) if isinstance(exc,ValueError) else 'Setup stopped. Check local preflight/systemd; preserve any existing configuration.'
        print(message,file=sys.stderr)
        raise SystemExit(1)

if __name__=='__main__': main()
