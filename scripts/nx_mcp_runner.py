"""Optional external MCP polling runner for an owner-configured provider adapter.

No model API credentials, repository writes or provider-specific CLI assumptions.
The adapter receives one brief via stdin and returns a bounded JSON result on
stdout. Configure a trusted adapter and its repository access outside the Core.
"""
import argparse
import json
import os
import signal
import subprocess
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Client:
    def __init__(self, endpoint, token):
        u = urlsplit(endpoint)
        if (u.scheme != 'https' and not (u.scheme == 'http' and u.hostname in ('localhost','127.0.0.1'))) or u.path != '/mcp' or u.username or u.password or u.query or u.fragment:
            raise ValueError('Use the approved HTTPS /mcp endpoint (HTTP loopback for fixtures only).')
        if not token:
            raise ValueError('Provide the existing named MCP token via NX_MCP_TOKEN.')
        self.endpoint, self.token = endpoint, token
        self.opener = build_opener(NoRedirect())

    def check_revision(self, expected):
        # Public health carries no authorization token. Fail closed on changes.
        with self.opener.open(Request(self.endpoint.removesuffix('/mcp')+'/health'),timeout=15) as res:
            state=json.loads(res.read(16384))
        if state.get('ok') is not True or state.get('revision')!=expected:
            raise RuntimeError('Office revision changed; update worker checkout and restart after reconciliation.')

    def call(self, name, arguments):
        req = Request(self.endpoint, data=json.dumps(dict(jsonrpc='2.0',id=1,method='tools/call',
            params=dict(name=name,arguments=arguments))).encode(),
            headers={'Authorization':'Bearer '+self.token,'Content-Type':'application/json','Accept':'application/json'})
        with self.opener.open(req, timeout=30) as res:
            packet=json.loads(res.read(2_000_000))
        if 'error' in packet or packet.get('result',{}).get('isError'):
            raise RuntimeError('MCP tool rejected the operation; reconcile before retrying.')
        return packet['result']['structuredContent']


def lease(row):
    return {k:row[k] for k in ('task','claim_id','seq')}


def execute(client, brief, argv, timeout=1200, heartbeat=30):
    row=brief['task']
    if brief.get('resumed'):
        raise RuntimeError('An existing claim must be reconciled manually. Adapter not restarted.')
    # Never forward the office bearer token or office owner password to child.
    env={k:v for k,v in os.environ.items() if k not in ('NX_MCP_TOKEN','NX_PASSWORD','NX_EMAIL','NX_SESSION_SECRET','NX_GITHUB_WEBHOOK_SECRET','NX_QUALITY_COLLECTOR_SECRET')}
    with tempfile.TemporaryFile() as src, tempfile.TemporaryFile() as out:
        src.write(json.dumps(brief,ensure_ascii=False).encode())
        src.seek(0)
        proc=subprocess.Popen(argv,stdin=src,stdout=out,stderr=subprocess.DEVNULL,env=env,start_new_session=True)
        started=time.monotonic()
        try:
            while proc.poll() is None:
                elapsed=time.monotonic()-started
                if elapsed>timeout or os.fstat(out.fileno()).st_size>65536:
                    raise RuntimeError('Adapter exceeded its time or output limit.')
                try:
                    proc.wait(timeout=min(heartbeat,max(.1,timeout-elapsed)))
                except subprocess.TimeoutExpired:
                    row=client.call('nx_work_progress',dict(lease(row),note='Configured executor process is running; awaiting reported evidence.'))
            if proc.returncode or os.fstat(out.fileno()).st_size>65536:
                raise RuntimeError('Adapter failed or returned excessive output.')
            out.seek(0)
            output=json.loads(out.read(65537))
            if not isinstance(output,dict) or output.get('state') not in ('done','blocked') or not isinstance(output.get('evidence'),str) or not output['evidence'].strip():
                raise RuntimeError('Adapter returned no valid evidence.')
            result={k:output[k] for k in ('state','evidence','learning','design_review','acceptance','project_context','change_set','rework','visual_routes') if k in output}
        except BaseException:
            if proc.poll() is None:
                try: os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError: pass
                try: proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try: os.killpg(proc.pid,signal.SIGKILL)
                    except ProcessLookupError: pass
                    proc.wait()
            # Fail closed: unknown side effects, no automatic repeat.
            try:
                client.call('nx_work_finish',dict(lease(row),state='blocked',evidence='Executor interrupted; reconcile branch, test results and external side effects before retry.'))
            except Exception:
                pass
            raise
    return client.call('nx_work_finish',dict(lease(row),**result))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--endpoint', required=True)
    parser.add_argument('--project',required=True,action='append',help='Explicitly approved linked project ID; repeat for additional projects')
    parser.add_argument('--flow',action='append',help='Restrict claims to approved workflows; repeat for multiple')
    parser.add_argument('--review-ci',action='store_true',help='Wait for authenticated candidate receipts before review claims')
    parser.add_argument('--expected-office-revision',help='Fail before claiming when the deployed office revision changes')
    parser.add_argument('--adapter-preflight',action='store_true')
    parser.add_argument('--strict-only',action='store_true',help='Only claim quality-versioned tasks')
    parser.add_argument('--once',action='store_true')
    parser.add_argument('--poll',type=int,default=15)
    parser.add_argument('adapter',nargs=argparse.REMAINDER,help='Trusted adapter command after --')
    args=parser.parse_args()
    argv=args.adapter[1:] if args.adapter[:1]==['--'] else args.adapter
    if not argv or args.poll<5:
        parser.error('An explicit trusted adapter and polling interval >=5s are required.')
    client=Client(args.endpoint,os.environ.get('NX_MCP_TOKEN'))
    if args.adapter_preflight:
        env={k:v for k,v in os.environ.items() if k not in ('NX_MCP_TOKEN','NX_PASSWORD','NX_EMAIL','NX_SESSION_SECRET','NX_GITHUB_WEBHOOK_SECRET','NX_QUALITY_COLLECTOR_SECRET')}
        subprocess.run([*argv,'--check',*args.project],check=True,timeout=120,env=env)
    def terminate(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,terminate)
    try:
        while True:
            if args.expected_office_revision: client.check_revision(args.expected_office_revision)
            brief=client.call('nx_work_claim',dict(projects=args.project,**({'flow':args.flow[0]} if args.flow and len(args.flow)==1 else {'flows':args.flow} if args.flow else {}),**({'review_ci':True} if args.review_ci else {}),**({'strict_only':True} if args.strict_only else {})))
            if brief.get('task'):
                if brief['task']['project'] not in args.project or (args.flow and brief['task']['flow'] not in args.flow) or (args.strict_only and brief['task'].get('quality_version')!=1):
                    raise RuntimeError('Existing claim is outside requested project. Reconcile it.')
                execute(client,brief,argv)
            elif args.once:
                return
            else:
                time.sleep(args.poll)
            if args.once:
                return
    except (Exception,KeyboardInterrupt):
        raise SystemExit('Runner stopped. Inspect the office journal and reconcile any claim before restarting.')


if __name__=='__main__':
    main()
