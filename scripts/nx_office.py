"""Single-owner VPS pilot. Run behind a TLS reverse proxy in one replica."""
import secrets
import hashlib
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
import hmac
import ipaddress
import json
import os
import queue
import re
import sqlite3
import threading
import time
import uuid
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, build_opener

import nx_budget
from nx_assess import scan
from nx_checks import NoRedirect
from nx_console import catalog
from nx_team import plan
from nx_catalog import resolve
from nx_service import classify, combine_stages
from nx_design import selection_policy, validate_selection, DESIGN_REVIEW_SCHEMA
import nx_engineering_evidence as acceptance
import nx_expert_guides as guides
import nx_project_context as context
import nx_quality as quality
from nx_native_scope import NATIVE_FLOWS

ROOT = Path(__file__).resolve().parents[1]
DB = os.environ.get('NX_DB', '/data/office.sqlite')
STATIC = ROOT/'console/vps/public'
ROLES = {r['id']:r for r in catalog()['roles']}
PROFILES = json.loads((ROOT/'registry/profiles.json').read_text())['profiles']
FLOWS = catalog()['flows']
PROJECTS = json.loads(os.getenv('NX_PROJECTS', '{}'))
PROVIDERS = json.loads(os.getenv('NX_PROVIDERS', '{}'))
CHANGES = threading.Condition()
WORK = queue.Queue()
SESSIONS = {}
FAILURES = {}
LOGIN_FAILURE_LIMIT = 12
LOGIN_FAILURE_WINDOW = 60
LOCK = threading.Lock()


def token_for(headers):
    cookie = SimpleCookie()
    cookie.load(headers.get('Cookie', ''))
    return cookie['nx_session'].value if 'nx_session' in cookie else ''


def signed_in(headers):
    with LOCK:
        return SESSIONS.get(token_for(headers), 0) > time.monotonic()


def client_ip(headers, client_address):
    """Client identity for login throttling behind the Coolify proxy.

    The first X-Forwarded-For entry is the original client when the trusted
    reverse proxy forwards the request. Invalid values fall back to the
    socket peer so a malformed header cannot mint unlimited identities.
    """
    forwarded = headers.get('X-Forwarded-For', '') if headers else ''
    candidate = forwarded.split(',', 1)[0].strip()
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        pass
    try:
        return str(ipaddress.ip_address(client_address[0]))
    except (TypeError, IndexError, ValueError):
        return 'unknown'


def check_login(email, password, client='unknown'):
    """Return (session_token, locked) for one client identity.

    Failures are tracked per client IP: scanner/bot failures from one
    address must never lock the owner out from another address.
    """
    with LOCK:
        now = time.monotonic()
        for key in list(FAILURES):
            FAILURES[key] = [t for t in FAILURES[key] if t > now-LOGIN_FAILURE_WINDOW]
            if not FAILURES[key]:
                del FAILURES[key]
        failures = FAILURES.setdefault(client, [])
        if len(failures) >= LOGIN_FAILURE_LIMIT:
            return None, True
        same_email = hmac.compare_digest(email.strip().lower().encode(), os.environ['NX_EMAIL'].strip().lower().encode())
        same_password = hmac.compare_digest(password.encode(), os.environ['NX_PASSWORD'].encode())
        if not (same_email and same_password):
            failures.append(now)
            return None, len(failures) >= LOGIN_FAILURE_LIMIT
        FAILURES.pop(client, None)
        for key in list(SESSIONS):
            if SESSIONS[key] <= now:
                del SESSIONS[key]
        token = secrets.token_urlsafe(32)
        SESSIONS[token] = now+28800
        return token, False


# Lifecycle of a journal task. Claim moves open->running and finish moves
# running->done/blocked (managed tasks still go through claim_work/
# update_work; write() only lets the owner reopen a blocked managed task).
TRANSITIONS = {'open':['running','review','blocked','done'],
               'queued':['running','open','blocked'],
               'running':['done','blocked','review','open'],
               'review':['done','blocked','open','running'],
               'blocked':['open','running'], 'done':['open'],
               'waiting':['open','blocked']}


def valid(ok):
    if not ok:
        raise ValueError('invalid input')


def field(data, key, limit=120):
    value = data.get(key)
    valid(isinstance(value, str) and 0 < len(value.strip()) <= limit)
    return value.strip()


def health():
    revision = os.getenv('NX_REVISION', '').strip().lower()
    if not re.fullmatch(r'[0-9a-f]{7,40}', revision):
        revision = 'unknown'
    try:
        version = (ROOT/'VERSION').read_text().strip()
    except OSError:
        version = 'unknown'
    try:
        init()
        with closing(connect()) as db:
            providers=db.execute('SELECT COUNT(*) FROM mcp_providers').fetchone()[0]
            tasks=db.execute('SELECT COUNT(*) FROM journal').fetchone()[0]
    except Exception:
        providers=tasks=-1
    return dict(ok=True, revision=revision, version=version or 'unknown', mcp_providers=providers, journal=tasks)


REPO = r'[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?/[A-Za-z0-9][A-Za-z0-9._-]*'


def repo_url(repo):
    valid(isinstance(repo, str) and re.fullmatch(REPO, repo) and '..' not in repo)
    return 'https://github.com/' + repo


def stored_projects():
    try:
        with closing(connect()) as db:
            db.execute('CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, profile TEXT, repo TEXT, auto INTEGER, stamp INTEGER)')
            rows = db.execute('SELECT id, profile, repo, auto FROM projects ORDER BY id').fetchall()
    except Exception:
        return {}
    projects = {}
    for ident, profile, repo, auto in rows:
        entry = dict(profile=profile, auto=bool(auto), source='console')
        if repo:
            entry['repo'] = repo
            entry['repo_url'] = repo_url(repo)
        projects[ident] = entry
    return projects


def save_project(data):
    ident = field(data, 'id', 60)
    valid(re.fullmatch('[a-z0-9][a-z0-9-]{0,59}', ident))
    profile = data.get('profile')
    valid(profile in PROFILES)
    repo = data.get('repo', '').strip() if isinstance(data.get('repo', ''), str) else ''
    if repo.startswith('https://github.com/'):
        repo = repo[len('https://github.com/'):].strip('/')
    if repo.endswith('.git'):
        repo = repo[:-4]
    if repo:
        repo_url(repo)  # validates owner/name shape
    auto = data.get('auto') in (True, 'yes', 'on', 'true')
    init()
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        if data.get('action') == 'remove':
            db.execute('DELETE FROM projects WHERE id=?', (ident,))
        else:
            db.execute('INSERT OR REPLACE INTO projects VALUES (?,?,?,?,?)',
                       (ident, profile, repo or None, int(auto), int(time.time() * 1000)))
        new = PROJECTS.get(ident,{}) if data.get('action')=='remove' else dict(repo=repo,profile=profile)
        for row in latest_rows(db):
            source=(row.get('acceptance_brief') or {}).get('target',{}).get('reuse_source')
            changed_target=row['project']==ident and (row.get('repo','').casefold()!=new.get('repo','').casefold() or row.get('profile')!=new.get('profile'))
            changed_source=source and source['project']==ident and source['repo'].casefold()!=new.get('repo','').casefold()
            if row.get('managed') and row['state'] in ('running','open') and (changed_target or changed_source):
                append(db,row,'blocked','تغير ربط المشروع أو المصدر. تحقق من المستودع الأصلي قبل استئناف العمل.')
    notify()
    return config()



def mcp_providers():
    try:
        with closing(connect()) as db:
            return [dict(id=r[0],name=r[1],scopes=r[2].split(','),stamp=r[3],last_used=r[4],family=r[5],mode=r[6],last_poll=r[7],poll_projects=json.loads(r[8]) if r[8] else [])
                    for r in db.execute('SELECT p.id,p.name,p.scopes,p.stamp,p.last_used,e.family,e.mode,e.last_poll,e.projects FROM mcp_providers p LEFT JOIN executor_profiles e ON e.id=p.id ORDER BY p.stamp')]
    except Exception:
        return []


def save_mcp_provider(data):
    """Generate/revoke named MCP provider tokens. Token shown once; only its
    SHA-256 hash is stored. Scopes: read (status/tasks) or read+write."""
    init()
    action = data.get('action', 'create')
    created = None
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        if action == 'remove':
            pid = field(data, 'id')
            db.execute('DELETE FROM mcp_providers WHERE id=?', (pid,))
            db.execute('DELETE FROM executor_profiles WHERE id=?',(pid,))
            for row in latest_rows(db):
                if row.get('managed') and row['state']=='running' and row.get('executor_id')==pid:
                    append(db,row,'blocked','ألغيت صلاحية المنفذ. تحقق من الفرع والنتائج قبل إعادة الاستلام.')
        elif action=='classify':
            pid=field(data,'id')
            family=data.get('family'); mode=data.get('mode')
            valid(family in quality.FAMILIES and mode in quality.MODES)
            valid(db.execute('SELECT id FROM mcp_providers WHERE id=? AND scopes=?',(pid,'read,write')).fetchone())
            valid(not any(r.get('executor_id')==pid and r['state']=='running' for r in latest_rows(db)))
            db.execute('INSERT OR REPLACE INTO executor_profiles VALUES (?,?,?,NULL,NULL)',(pid,family,mode))
        else:
            name = field(data, 'name', 60)
            valid(re.fullmatch(r'[A-Za-z0-9 _\-\u0600-\u06FF]+', name))
            scopes = 'read,write' if data.get('scopes') == 'write' else 'read'
            token = 'nxmcp_' + secrets.token_urlsafe(36)
            pid = str(uuid.uuid4())
            db.execute('INSERT INTO mcp_providers VALUES(?,?,?,?,?,NULL)',
                       (pid, name, hashlib.sha256(token.encode()).hexdigest(), scopes, int(time.time()*1000)))
            family=data.get('family'); mode=data.get('mode')
            if family or mode:
                valid(scopes=='read,write' and family in quality.FAMILIES and mode in quality.MODES)
                db.execute('INSERT INTO executor_profiles VALUES (?,?,?,NULL,NULL)',(pid,family,mode))
            created = dict(id=pid, name=name, scopes=scopes.split(','), token=token)
    notify()
    result = dict(providers=mcp_providers())
    if created:
        result['created'] = created
    return result


def mcp_identity(header):
    """Return scopes list or None. Env token = full; provider tokens by hash."""
    if not header.startswith('Bearer '):
        return None
    token = header[7:]
    env = os.environ.get('NX_MCP_TOKEN', '')
    if len(env) >= 32 and hmac.compare_digest(token, env):
        return dict(id='legacy-env',name='Legacy MCP',scopes=['read','write'])
    digest = hashlib.sha256(token.encode()).hexdigest()
    try:
        with closing(connect()) as db, db:
            row = db.execute('SELECT id,scopes,name FROM mcp_providers WHERE token_hash=?', (digest,)).fetchone()
            if row:
                db.execute('UPDATE mcp_providers SET last_used=? WHERE id=?', (int(time.time()*1000), row[0]))
                return dict(id=row[0],name=row[2],scopes=row[1].split(','),named=True)
    except Exception:
        pass
    return None

def mcp_authorize(header):
    actor=mcp_identity(header)
    return actor['scopes'] if actor else None

def config():
    projects = {}
    for key, value in PROJECTS.items():
        valid(re.fullmatch('[a-z0-9-]+', key) and value.get('profile') in PROFILES)
        valid(isinstance(value.get('auto', False), bool))
        entry = dict(profile=value['profile'], auto=value.get('auto', False), source='env')
        if value.get('repo'):
            entry['repo'] = value['repo']
            entry['repo_url'] = repo_url(value['repo'])
        projects[key] = entry
    for key, value in PROVIDERS.items():
        valid(re.fullmatch('[a-z0-9-]+', key) and value['url'].startswith('https://')
              and value['model'] and re.fullmatch('NX_KEY_[A-Z0-9_]+',value['secret']))
    projects.update(stored_projects())
    core_repo = os.getenv('NX_CORE_REPO', 'wa1eeed/nx-engineering-core')
    scopes = [s.strip() for s in os.getenv('NX_MCP_SCOPES', 'read').split(',') if s.strip()]
    valid(all(s in ('read', 'write') for s in scopes))
    try:
        with closing(connect()) as db:
            budget_report = nx_budget.report(db)
    except Exception:
        budget_report = {}
    try:
        with closing(connect()) as db:
            quality_metrics=quality.performance(latest_rows(db))
    except sqlite3.OperationalError:
        quality_metrics={}
    return dict(quality_metrics=quality_metrics, projects=projects, providers=[k for k,v in PROVIDERS.items() if os.getenv(v['secret'])],
                profiles=list(PROFILES), core_repo=core_repo, core_url=repo_url(core_repo),
                budgets=budget_report,
                mcp=dict(transport='http', endpoint='/mcp', command='python3 scripts/nx_mcp.py', scopes=scopes, providers=mcp_providers()))


def connect():
    return sqlite3.connect(DB,timeout=8)


def init():
    with closing(connect()) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS journal (id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT, seq INTEGER, body TEXT, UNIQUE(task,seq))')
        db.execute('CREATE TABLE IF NOT EXISTS scans (project TEXT PRIMARY KEY, rev TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, profile TEXT, repo TEXT, auto INTEGER, stamp INTEGER)')
        db.execute('CREATE TABLE IF NOT EXISTS mcp_providers (id TEXT PRIMARY KEY, name TEXT, token_hash TEXT, scopes TEXT, stamp INTEGER, last_used INTEGER)')
        db.execute('CREATE TABLE IF NOT EXISTS learning (id TEXT PRIMARY KEY, body TEXT)')
        guides.init(db)
        context.init(db)
        quality.init(db)

def recover():
    with closing(connect()) as db, db:
        for item in latest_rows(db):
            if not item.get('managed') and item['state'] in ('running','queued'):
                append(db,item,'blocked','توقف الخادم أثناء التنفيذ. تحقق قبل إعادة الطلب.')


def latest_rows(db):
    return [json.loads(r[0]) for r in db.execute('SELECT body FROM journal WHERE id IN (SELECT max(id) FROM journal GROUP BY task) ORDER BY id DESC')]


def experts():
    """Per-expert performance derived only from the journal; unknown stays unknown."""
    with closing(connect()) as db:
        rows=[json.loads(r[0]) for r in db.execute('SELECT body FROM journal ORDER BY id')]
    now=int(time.time()*1000)
    by={}
    for row in rows:
        e=by.setdefault(row['expert'],{'expert':row['expert'],'events':0,'tasks':{},'projects':set(),'modes':{},'last_activity':0,'first_seen':row['stamp']})
        e['events']+=1; e['projects'].add(row['project']); e['last_activity']=max(e['last_activity'],row['stamp'])
        e['modes'][row['mode']]=e['modes'].get(row['mode'],0)+1
        task=e['tasks'].setdefault(row['task'],{'created':row['stamp'],'state':row['state'],'stamp':row['stamp'],'title':row['title'],'project':row['project']})
        task.update(state=row['state'],stamp=row['stamp'],title=row['title'],project=row['project'], executor=row.get('executor_name'),note=row.get('note'),claim_until=row.get('claim_until'))
    out=[]
    for e in by.values():
        tasks=list(e['tasks'].values())
        states={}
        for task in tasks: states[task['state']]=states.get(task['state'],0)+1
        cycles=[task['stamp']-task['created'] for task in tasks if task['state']=='done']
        active=[task for task in tasks if task['state']=='running' and (not task['claim_until'] or task['claim_until']>now)]
        out.append({'expert':e['expert'],'events':e['events'],'tasks_total':len(tasks),'states':states,
                    'done':states.get('done',0),'open':len(tasks)-states.get('done',0),
                    'overdue':sum(1 for task in tasks if task['state']!='done' and now-task['stamp']>86400000),
                    'projects':sorted(e['projects']),'modes':e['modes'],
                    'last_activity':e['last_activity'],'first_seen':e['first_seen'],
                    'avg_cycle_ms':round(sum(cycles)/len(cycles)) if cycles else None,
                    'presence':'working' if active else 'review' if states.get('review') else 'blocked' if states.get('blocked') else 'assigned' if states.get('open') else 'idle',
                    'current':max(active,key=lambda x:x['stamp'])['title'] if active else None,
                    'current_activity':max(active,key=lambda x:x['stamp']) if active else None})
    return sorted(out,key=lambda x:-x['last_activity'])


def append(db, old, state, note):
    row = dict(old,state=state,note=note,seq=old.get('seq',0)+1,stamp=int(time.time()*1000))
    if row.get('acceptance_brief'):
        if state=='blocked' and row.get('acceptance_gate',{}).get('status')!='blocked':
            row['acceptance_gate']=dict(status='blocked',verification='not-observed')
        elif state=='open' and old.get('state')=='blocked':
            row.update(acceptance_gate=acceptance.initial_gate(),acceptance=None)

    db.execute('INSERT INTO journal(task,seq,body) VALUES(?,?,?)',(row['task'],row['seq'],json.dumps(row)))
    return row


def create(db,data):
    mode = data.get('mode','manual')
    if mode == 'service':
        return service_request(db,data)
    project = field(data,'project')
    expert = field(data,'expert')
    title = field(data,'title')
    valid(expert in ROLES and mode in ('manual','plan','scan','provider','orchestrate'))
    item = dict(task=str(uuid.uuid4()),expert=expert,project=project,title=title,mode=mode)
    if mode == 'plan':
        valid(data.get('profile') in PROFILES and data.get('flow') in FLOWS)
        item.update(profile=data['profile'],flow=data['flow'])
    if mode == 'scan':
        valid(project in PROJECTS or project in stored_projects())
    if mode == 'provider':
        valid(data.get('provider') in config()['providers'] and data.get('consent')=='yes')
        item['provider']=data['provider']
    note = data.get('note','')
    valid(isinstance(note,str) and len(note)<=300)
    item['brief']=note
    if mode == 'orchestrate':
        valid(data.get('profile') in PROFILES and data.get('flow') in FLOWS)
        return orchestrate(db, project, title, note, data['profile'], data['flow'])
    if data.get('idem'):
        valid(isinstance(data['idem'],str) and re.fullmatch(r'[A-Za-z0-9._-]{8,80}',data['idem']))
        item['idem']=data['idem']
    return append(db,item,'open' if mode=='manual' else 'queued',note or 'تم تسجيل الطلب')


def orchestrate(db, project, title, brief, profile, flow, routing=None, request_id=None, acceptance_target=None):
    """Request in, expert pipeline out: stages from the team plan, each expert
    briefed with the project repo/context/skills. Stage 1 opens immediately;
    later stages wait and open automatically when the previous stage is done.
    Execution of each stage is by the assigned expert's provider/agent via
    branch+PR; the journal is the control record."""
    p = plan(profile, flow)
    pipeline = str(uuid.uuid4())
    if routing:
        p['stages'] = [['technical-lead']] if flow=='project-intelligence' else combine_stages(flow,routing['matches'],FLOWS,title+' '+brief)
        p['skills'] = [x['id'] for x in resolve(profile,project_id=project)['skills']]
    strict=bool(routing and quality.enforced(project,flow))
    if strict:
        p['stages']=quality.stages(p['stages'])
    linked = {**PROJECTS, **stored_projects()}.get(project, {})
    repo = linked.get('repo') or project
    first = None
    for stage_no, stage in enumerate(p['stages']):
        for expert in stage:
            item = dict(task=str(uuid.uuid4()), expert=expert, project=project,
                        title=title, mode='orchestrate', pipeline=pipeline,
                        stage=stage_no, stages=len(p['stages']), profile=profile,
                        flow=flow, brief=brief, repo=repo, skills=p['skills'])
            note = (f"مرحلة {stage_no+1}/{len(p['stages'])} · {expert} · المشروع {project} · الريبو {repo} · "
                    f"اقرأ دستور المشروع وdocs/nx/PROJECT_CONTEXT.md قبل العمل · المهارات: {', '.join(p['skills'][:6])}"
                    + (f" · الطلب: {brief}" if brief else ""))
            if routing:
                item.update(managed=True,routing=routing,request_id=request_id,request_head=first is None)
                if strict:
                    item.update(quality_version=quality.VERSION,quality_access=quality.access(expert))
                policy=selection_policy(flow,expert,routing['matches'])
                if policy:
                    item['design_policy']=policy
                if acceptance_target is not None:
                    item['acceptance_brief']=acceptance.build_brief(item,routing,acceptance_target)
                    item['acceptance_gate']=acceptance.initial_gate()
            row = append(db, item, 'open' if stage_no == 0 else 'waiting',
                         note if stage_no == 0 else note + ' · بانتظار اكتمال المرحلة السابقة')
            first = first or row
    return dict(first, pipeline=pipeline, stages=len(p['stages']),
                experts=[e for stage in p['stages'] for e in stage])


def advance_pipeline(db, done_row):
    """Open the next stage when every expert in the current stage is done."""
    if not done_row.get('pipeline'):
        return []
    rows = latest_rows(db)
    mine = [r for r in rows if r.get('pipeline') == done_row['pipeline']]
    stage = done_row['stage']
    if any(r['state'] != 'done' for r in mine if r['stage'] == stage):
        return []
    # The pipeline may complete pre-deploy work without making a live claim.
    # Mark the final completion records pending only after all stages finish.
    if stage == done_row.get('stages',0)-1 and all(r['state']=='done' for r in mine):
        for final in mine:
            if final['stage']==stage and final.get('acceptance_brief',{}).get('deployment_required'):
                append(db,dict(final,acceptance_gate=acceptance.deployment_gate(final)),'done',
                       'اكتملت المراجعات قبل النشر — بانتظار تحقق المالك من النشر الفعلي')
    opened = []
    for r in mine:
        if r['stage'] == stage + 1 and r['state'] == 'waiting':
            opened.append(append(db, r, 'open', 'اكتملت المرحلة السابقة — بدأت مرحلتك. اقرأ مخرجات المرحلة السابقة في سجل المهمة قبل العمل.'))
    return opened

def transition(db,task,seq,state,note,internal=False):
    old=db.execute('SELECT body FROM journal WHERE task=? ORDER BY seq DESC LIMIT 1',(task,)).fetchone()
    valid(old)
    item=json.loads(old[0])
    valid(item['seq']==seq and (internal or state in TRANSITIONS.get(item['state'],[])))
    return append(db,item,state,note)


def notify():
    with CHANGES:
        CHANGES.notify_all()


CLAIM_MS = 30 * 60 * 1000
LEARNING_KINDS = ('skill', 'component', 'standard', 'reference', 'project-knowledge', 'none')
LEARNING_SCOPES = ('global', 'sector', 'project', 'experimental')


def service_request(db, data):
    project = field(data, 'project', 60)
    linked={**PROJECTS, **stored_projects()}
    spec = linked.get(project)
    valid(spec and spec.get('repo'))
    data=dict(data)
    if data.get('source_project'):
        source=field(data,'source_project',60)
        source_spec=linked.get(source,{})
        valid(source_spec.get('repo') and source_spec['repo'].casefold()!=spec['repo'].casefold())
        kind=field(data,'asset_type',40)
        valid(kind in acceptance.ASSET_TYPES)
        data['reuse_source']=dict(project=source,repo=source_spec['repo'],asset_type=kind,locator=field(data,'asset_locator',300),access='read-only')
    else:
        valid(not data.get('asset_type') and not data.get('asset_locator'))
        data.pop('reuse_source',None)
    title = field(data, 'title')
    brief = data.get('note', '')
    valid(isinstance(brief, str) and len(brief) <= 3000)
    idem = field(data, 'idempotency_key', 80)
    valid(re.fullmatch(r'[A-Za-z0-9._-]{8,80}', idem))
    if data.get('flow')=='project-intelligence':
        valid(not any(data.get(k) for k in ('target_environment','target_url','surface_hint','deployment_required','reuse_source')))
    new_context=any(data.get(k) for k in ('target_environment','target_url','surface_hint','deployment_required','reuse_source'))
    for r in latest_rows(db):
        if r.get('request_id') == idem and r.get('request_head'):
            valid(r['project'] == project and r['title'] == title and r['brief'] == brief and
                  r.get('routing',{}).get('requested_flow','auto') == (data.get('flow') or 'auto'))
            if r.get('acceptance_brief'):
                old=r['acceptance_brief']
                target=acceptance.request_target(data,r['flow'],title,brief)
                valid(old['target']==dict(project=r['project'],repo=r['repo'],profile=r['profile'],**target['target'])
                      and old['deployment_required']==target['deployment_required']
                      and old['deployment_reason']==target['deployment_reason'])
            else:
                valid(not new_context)
            return dict(r, experts=[x['expert'] for x in latest_rows(db) if x.get('pipeline') == r['pipeline']])
    routing = classify(title, brief)
    requested = data.get('flow')
    if requested and requested != 'auto':
        valid(requested in FLOWS)
        routing = dict(routing, flow=requested, method='owner-override', needs_triage=False)
        if requested=='project-intelligence':
            routing['matches']=[]
    routing['requested_flow'] = requested or 'auto'
    return orchestrate(db, project, title, brief, spec['profile'], routing['flow'],
                       routing=routing, request_id=idem,
                       acceptance_target=acceptance.request_target(data,routing['flow'],title,brief))


def pipeline_brief(db, row):
    others = [x for x in latest_rows(db) if x.get('pipeline') == row.get('pipeline')]
    role = ROLES[row['expert']]
    design_policy=row.get('design_policy')
    return dict(task=row, quality_candidate=quality.prior_revision(row,others) if row.get('quality_version') else None, quality_access=row.get('quality_access'), quality_visual_routes=quality.planned_routes(row,others) if row.get('quality_version') else [], quality_baseline=quality.baseline(row,others) if row.get('quality_version') else None, previous_project_context=context.get(db,row['project'],row['repo']), instructions=row.get('instruction_snapshot',{}).get('text') or role['guide']+'\n\n## NX shared operating policy\n'+role['policy_en'], role_mode=role['mode'],
                instruction_version=row.get('instruction_snapshot',{}).get('version') or dict(role=role['version'],sha256=role['guide_hash'],policy_sha256=role['policy_hash']),
                core_repo=os.getenv('NX_CORE_REPO','wa1eeed/nx-engineering-core'), project_context='docs/nx/PROJECT_CONTEXT.md',
                skill_paths=['skills/'+s+'/SKILL.md' for s in row['skills']],
                design_policy=design_policy, acceptance_brief=row.get('acceptance_brief'),
                design_sources=design_policy['candidates'] if design_policy else
                    [{k:s[k] for k in ('name','url','status','guidance')}
                     for s in catalog()['sources'] if row['expert'] in s['roles']],
                previous_results=[{k:x.get(k) for k in ('expert','stage','evidence','note','executor_name','design_review','acceptance','acceptance_gate')}
                                  for x in others if x['stage'] < row['stage'] and x['state']=='done'],
                peer_results=[{k:x.get(k) for k in ('expert','evidence','executor_name','design_review','acceptance','acceptance_gate')}
                              for x in others if x['stage']==row['stage'] and x['state']=='done'],
                instruction='Read the target repository instructions and scoped skills. Only execute within '
                            'the owner request and role; use a feature branch and reviewed PR for changes. '
                            'Report verifiable progress, evidence and learning. Do not merge, deploy, '
                            'publish private data, or assume permission to modify another repository. ' + ('Read-only project intelligence: no product edits; produce project_context with all ten evidence sections; do not include customer data or secrets.' if row.get('flow')=='project-intelligence' else 'Revalidate any previous context against the actual current Git revision; never assume it is current.'))


def expire_claims(db):
    now = int(time.time()*1000)
    for row in latest_rows(db):
        if row.get('managed') and row['state']=='running' and row.get('claim_until',0)<=now:
            append(db, row, 'blocked', 'انتهت مهلة متابعة المنفذ. تحقق من الفرع والنتائج قبل استئناف المهمة.')


def check_claim_actor(db, actor):
    # Named authorization is rechecked under the same write lock as the lease.
    # This closes the race between authentication and an owner token revocation.
    if actor.get('named'):
        entry=db.execute('SELECT scopes FROM mcp_providers WHERE id=?',(actor['id'],)).fetchone()
        valid(entry and 'write' in entry[0].split(','))


def worker_preflight(actor, data):
    """Validate a dedicated documentation worker without acquiring a task."""
    quality.require(actor and actor.get('named') and 'write' in actor['scopes'],
                    'named write-scoped worker token required')
    flows=data.get('flows',['documentation'])
    quality.require(isinstance(flows,list) and flows and all(isinstance(f,str) and f in NATIVE_FLOWS for f in flows), 'unsupported native workflows')
    family=data.get('family')
    quality.require(family in ('codex','claude'), 'unsupported worker family')
    project=field(data,'project',60)
    repo=field(data,'repo',200)
    expected=field(data,'revision',40)
    quality.require(re.fullmatch(r'[a-f0-9]{40}',expected) and health()['revision']==expected,
                    'office build revision is unknown or differs from reviewed candidate')
    spec={**PROJECTS,**stored_projects()}.get(project,{})
    quality.require(spec.get('repo','').casefold()==repo.casefold(), 'project link does not match worker allowlist')
    quality.require(quality.enforced(project,'documentation'), 'strict project not enabled')
    workflows=json.loads(os.getenv('NX_QUALITY_WORKFLOWS','{}')).get(repo.casefold(),[])
    quality.require(isinstance(workflows,list) and workflows and all(isinstance(x,str) and x.strip() for x in workflows),
                    'required CI workflow names not configured')
    quality.require(len(os.environ.get('NX_GITHUB_WEBHOOK_SECRET',''))>=32,
                    'GitHub webhook secret not configured')
    with closing(connect()) as db:
        profile=quality.profile(db,actor)
        quality.require(profile==dict(family=family,mode='execute' if family=='codex' else 'review'),
                        'connector classification does not match dedicated worker')
        quality.require(not any(r.get('managed') and r['state'] in ('running','blocked')
                                and r.get('executor_id')==actor['id'] for r in latest_rows(db)),
                        'existing worker claim requires reconciliation')
    return dict(ready=True,revision=expected,project=project,repo=repo,family=family,flow='documentation',
                flows=flows,ci_workflows=workflows,verification='configuration-only; actual model and webhook delivery not proven')


def claim_work(actor, data):
    valid(actor and 'write' in actor['scopes'])
    pipeline = data.get('pipeline')
    project = data.get('project')
    valid(pipeline is None or isinstance(pipeline,str))
    valid(project is None or isinstance(project,str))
    allowed=data.get('projects'); flow=data.get('flow'); flows=data.get('flows')
    review_ci=data.get('review_ci',False)
    valid(type(review_ci) is bool)
    valid(flows is None or (flow is None and isinstance(flows,list) and 1<=len(flows)<=len(FLOWS) and all(isinstance(f,str) and f in FLOWS for f in flows)))
    strict_only=data.get('strict_only',False)
    valid(type(strict_only) is bool)
    valid(allowed is None or (project is None and isinstance(allowed,list) and 1<=len(allowed)<=100 and all(isinstance(p,str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{0,59}',p) for p in allowed)))
    valid(flow is None or (isinstance(flow,str) and flow in FLOWS))
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        check_claim_actor(db,actor)
        expire_claims(db)
        rows = latest_rows(db)
        projects = {**PROJECTS, **stored_projects()}
        valid(allowed is None or all(p in projects and projects[p].get('repo') for p in allowed))
        # Named Muse providers (e.g. "Muse NX") classify themselves as
        # family=muse/mode=both, persisted in executor_profiles; previously
        # an unclassified Muse NX matched no strict task at all.
        prof=quality.classify_muse(db,actor)
        quality.poll(db,actor,allowed or ([project] if project else []))
        def matches_link(r):
            spec = projects.get(r['project'], {})
            source=r.get('acceptance_brief',{}).get('target',{}).get('reuse_source')
            source_matches=not source or projects.get(source['project'],{}).get('repo','').casefold()==source['repo'].casefold()
            return spec.get('repo','').casefold() == r['repo'].casefold() and spec.get('profile') == r['profile'] and source_matches
        for r in rows:
            if r.get('managed') and r['state'] in ('running','open') and not matches_link(r):
                append(db,r,'blocked','تغير ربط المشروع أو ملفه. تحقق من المستودع الأصلي قبل استئناف العمل.')
        rows = latest_rows(db)
        # Retry returns the same active claim, never a second assignment.
        current = next((r for r in rows if r.get('managed') and r['state']=='running'
                        and r.get('executor_id')==actor['id']), None)
        if current:
            # Backfill an honest executor_family on a claim taken before
            # auto-classification existed, so author tracking stays true.
            if prof.get('family')=='muse' and current.get('executor_family')!='muse':
                current=append(db,dict(current,executor_family='muse'),'running',
                               'صُنّف المنفذ تلقائياً ضمن عائلة Muse لاستكمال المهمة.')
            return dict(pipeline_brief(db,current),resumed=True)
        # Count why each task is not claimable so a waiting result is
        # diagnosable instead of a bare "No claimable task".
        counts={}
        def bump(reason):
            counts[reason]=counts.get(reason,0)+1
        managed=[r for r in rows if r.get('managed')]
        counts['not_managed']=len(rows)-len(managed)
        open_rows=[]
        for r in managed:
            if r['state']=='open':
                open_rows.append(r)
            else:
                bump('state_'+r['state'])
        eligible=[]
        for r in open_rows:
            if ((not pipeline or r['pipeline']==pipeline) and (not project or r['project']==project)
                    and (allowed is None or r['project'] in allowed) and (flow is None or r['flow']==flow)
                    and (flows is None or r['flow'] in flows)
                    and (not strict_only or r.get('quality_version')==quality.VERSION)):
                eligible.append(r)
            else:
                bump('filter_mismatch')
        compatible_rows=[]
        for r in eligible:
            if quality.compatible(r,rows):
                compatible_rows.append(r)
            else:
                bump('incompatible_active_task')
        eligible=[]
        for r in compatible_rows:
            if quality.allowed(r,rows,actor,prof):
                eligible.append(r)
            elif r.get('quality_version') and (not prof or prof.get('family') not in quality.FAMILIES
                                                or prof.get('mode') not in quality.MODES):
                bump('provider_unclassified')
            elif r.get('quality_access')=='review' and prof.get('family') in quality.actors(r,rows):
                bump('reviewer_not_independent')
            else:
                bump('provider_mode_not_allowed')
        waiting_for_evidence=[]
        def ready(r):
            if r.get('quality_version') and (r['expert']=='code-reviewer' or (review_ci and r.get('quality_access')=='review')):
                try:
                    quality.check_final(db,dict(r,executor_family=prof.get('family')),quality.prior_revision(r,rows),rows)
                except ValueError as exc:
                    waiting_for_evidence.append(str(exc)); return False
            return True
        ready_rows=[]
        for r in eligible:
            if ready(r):
                ready_rows.append(r)
            else:
                bump('waiting_for_evidence')
        eligible=ready_rows
        counts={k:v for k,v in counts.items() if v}
        if not eligible:
            summary=', '.join(f'{k}={v}' for k,v in sorted(counts.items())) or 'no tasks'
            provider=(f"{prof['family']}/{prof['mode']}" if prof else 'unclassified')
            message=(f'No claimable task for provider {actor.get("name")} ({provider}): {summary}. '
                     'Poll again after the current stage completes.')
            if waiting_for_evidence:
                message+=' Waiting evidence: '+waiting_for_evidence[0]
            result = dict(task=None, status='waiting', message=message,
                          diagnostics=dict(counts=counts,provider=prof or None,
                                           waiting_for_evidence=waiting_for_evidence[:3]))
        else:
            row = min(eligible,key=lambda x:(x['stamp'],x['stage'],x['task']))
            role=ROLES[row['expert']]
            scope_override = ('\n\n## D77 — binding task scope and conflict resolution\n'
                              'For this strict request, respect the target project constitution and existing design identity. '
                              'D72 light AffectUI/NX-blue/no-navy styling is specific to the NX Core office, not a universal redesign instruction. '
                              'Apply visual contrast, responsive, selector and deployed-UI checks only to visual work and its actual supported surfaces. '
                              'Do not fabricate visual evidence for documentation, security or backend work. '
                              'Pre-deploy verification is not live deployment; never deploy or merge. '
                              'The quality_access field is authoritative: read/review roles must not write; strict review must be family-independent unless Muse is the sole executor family, recorded honestly as executor_family muse. '
                              'A conflict with mandatory safety or project constraints is blocked for clarification. '
                              'Read only applicable skills and use the existing project stack unless a justified approved change is necessary.'
                              if row.get('quality_version') else '')
            snapshot=dict(text=role['guide']+'\n\n## NX shared operating policy\n'+role['policy_en']+scope_override,
                          version=dict(role=role['version'],sha256=role['guide_hash'],policy_sha256=role['policy_hash']))
            row = dict(row,executor_id=actor['id'],executor_name=actor['name'],executor_family=prof.get('family'),
                       claim_id=str(uuid.uuid4()),claim_until=int(time.time()*1000)+CLAIM_MS,instruction_snapshot=snapshot)
            row = append(db,row,'running','استلم المنفذ '+actor['name']+' مهمة '+row['expert'])
            result = dict(pipeline_brief(db,row),resumed=False)
            if row.get('quality_version') and row.get('quality_access')=='review' and (review_ci or row['expert']=='code-reviewer'):
                result['quality_receipts']=quality.check_final(db,row,quality.prior_revision(row,rows),rows)
    notify()
    return result


def learn(db,row,proposal):
    valid(isinstance(proposal,dict))
    kind = proposal.get('kind')
    valid(kind in LEARNING_KINDS)
    if kind == 'none':
        return None
    scope = proposal.get('scope')
    valid(scope in LEARNING_SCOPES)
    title = field(proposal,'title',120)
    summary = field(proposal,'summary',1200)
    source = field(proposal,'source',300)
    item = dict(id=str(uuid.uuid4()),task=row['task'],pipeline=row['pipeline'],
                project=row['project'],expert=row['expert'],kind=kind,scope=scope,
                title=title,summary=summary,source=source,status='proposed',
                stamp=int(time.time()*1000))
    if row.get('acceptance_brief'):
        item.update(acceptance.learning_details(proposal))
    learning_plain(item)
    db.execute('INSERT INTO learning VALUES(?,?)',(item['id'],json.dumps(item)))
    return item


def learning_plain(item):
    # D69: every proposal must be owner-readable and approvable. Legacy items
    # recorded before plain fields existed are backfilled only from their own
    # summary/source/scope, never invented beyond that record.
    summary=(item.get('summary') or item.get('title') or '').strip()
    scope={'global':'كل مشاريع NX','sector':'مشاريع القطاع نفسه','project':'هذا المشروع فقط','experimental':'تجريبي حتى يثبت'}.get(item.get('scope'),item.get('scope') or 'حسب نطاق المقترح')
    defaults=dict(
        owner_summary=summary,
        why='لأن العمل الفعلي أظهر هذه الحاجة: '+summary,
        where=f"يطبق على {scope} ({item.get('project','')}) بعد مراجعة تغيير مركزي.",
        acceptance_effect='الاعتماد يسمح فقط بإعداد PR مركزي للمراجعة؛ لا يطبق تلقائياً على أي مشروع ولا ينشر شيئاً.',
        evidence='المصدر المسجل للمقترح: '+(item.get('source') or 'غير موثق'))
    for key,value in defaults.items():
        if not (isinstance(item.get(key),str) and item[key].strip()):
            item[key]=value[:700]
    return item


def learning_ready(item,rows):
    related=[r for r in rows if r.get('pipeline')==item.get('pipeline') and r.get('quality_version')]
    return not related or (any(r.get('quality_verification') for r in related) and any(r.get('learning_id')==item['id'] for r in related))


def learning_items(db):
    rows=latest_rows(db)
    return [dict(item,approval_ready=learning_ready(item,rows)) for item in (learning_plain(json.loads(r[0])) for r in db.execute('SELECT body FROM learning ORDER BY rowid DESC'))]


def review_learning(data):
    status = data.get('status')
    valid(status in ('accepted-for-pr','dismissed'))
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        if data.get('all') is True:
            rows=db.execute('SELECT body FROM learning ORDER BY rowid').fetchall()
            decided=[]
            for (body,) in rows:
                item=learning_plain(json.loads(body))
                if item['status']!='proposed' or (status=='accepted-for-pr' and not learning_ready(item,latest_rows(db))):
                    continue
                acceptance.learning_details(item)
                item.update(status=status,reviewed_at=int(time.time()*1000))
                db.execute('UPDATE learning SET body=? WHERE id=?',(json.dumps(item),item['id']))
                decided.append(item['id'])
            result=dict(status=status,count=len(decided),ids=decided)
        else:
            old=db.execute('SELECT body FROM learning WHERE id=?',(field(data,'id'),)).fetchone()
            valid(old)
            item=learning_plain(json.loads(old[0]))
            valid(item['status']=='proposed')
            quality.require(status!='accepted-for-pr' or learning_ready(item,latest_rows(db)),'learning requires independently verified pipeline and current proposal')
            acceptance.learning_details(item)
            item.update(status=status,reviewed_at=int(time.time()*1000))
            db.execute('UPDATE learning SET body=? WHERE id=?',(json.dumps(item),item['id']))
            result=item
    notify()
    return result


def quality_rework(db,row,rejection):
    """Only explicit terminal independent review rejection, never a lost lease.
    Preserve journal and accepted branch head; cap retries and require review again."""
    if not row.get('quality_version') or row['expert']!='code-reviewer' or row['state']!='blocked' or not isinstance(rejection,dict):
        return
    rows=[x for x in latest_rows(db) if x.get('pipeline')==row['pipeline']]
    writer=next((x for x in rows if x['task']==rejection.get('writer_task') and x.get('quality_access')=='write' and x['state']=='done'),None)
    rev=quality.prior_revision(row,rows)
    old_attempt=max((x.get('quality_attempt',0) for x in rows),default=0)
    authors=quality.actors(row,rows)
    quality.require(writer and rev and (row.get('acceptance') or {}).get('revision')==rev
                    and (row.get('executor_family') not in authors
                         or quality.sole_muse(authors,row.get('executor_family'))),
                    'rework must identify reviewed candidate and actual writer')
    why=field(rejection,'reason',800)
    if old_attempt>=2:
        return
    original=quality.baseline(row,rows)
    authors=sorted(quality.actors(row,rows))
    for item in rows:
        if item['stage']<writer['stage']:
            continue
        if item.get('learning_id'):
            old=db.execute('SELECT body FROM learning WHERE id=?',(item['learning_id'],)).fetchone()
            if old:
                lesson=json.loads(old[0])
                if lesson.get('status')=='proposed':
                    lesson.update(status='dismissed',reason='Superseded by independent rework')
                    db.execute('UPDATE learning SET body=? WHERE id=?',(json.dumps(lesson),lesson['id']))
        item=dict(item,quality_attempt=old_attempt+1,quality_prior_authors=authors,quality_original_baseline=original,
                  quality_rework_reason=why,quality_revision=None,quality_base_revision=None,quality_changed_paths=[],
                  acceptance=None,acceptance_gate=acceptance.initial_gate(),quality_verification=None,
                  claim_id=None,finish_seq=None,finish_fingerprint=None,evidence=None,learning_id=None,learning_assessment=None,executor_id=None,executor_name=None,executor_family=None)
        if item['stage']==writer['stage']:
            item['quality_repair_base']=rev
        else:
            item.pop('quality_repair_base',None)
        append(db,item,'open' if item['stage']==writer['stage'] else 'waiting',
               'إعادة تحسين بعد رفض مستقل · '+why)


def update_work(actor,data,finish=False):
    valid(actor and 'write' in actor['scopes'])
    task=field(data,'task')
    claim=field(data,'claim_id')
    valid(type(data.get('seq')) is int)
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        check_claim_actor(db,actor)
        stored=db.execute('SELECT body FROM journal WHERE task=? ORDER BY seq DESC LIMIT 1',(task,)).fetchone()
        valid(stored)
        row=json.loads(stored[0])
        valid(row.get('managed') and row.get('executor_id')==actor['id'] and row.get('claim_id')==claim)
        spec = {**PROJECTS, **stored_projects()}.get(row['project'], {})
        valid(spec.get('repo','').casefold()==row['repo'].casefold() and spec.get('profile')==row['profile'])
        fingerprint=hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        # Safe repeat of a completed result with the same lease and sequence.
        if finish and row.get('finish_seq') == data.get('seq') and row['state'] in ('done','blocked'):
            valid(row.get('finish_fingerprint')==fingerprint)
            return row
        valid(row['state']=='running' and row['seq']==data.get('seq') and row['claim_until']>int(time.time()*1000))
        if finish:
            state=data.get('state','done')
            valid(state in ('done','blocked'))
            evidence=field(data,'evidence',1800)
            proposal=data.get('learning')
            if row.get('acceptance_brief'):
                report,gate=acceptance.validate_report(row['acceptance_brief'],data.get('acceptance'),state)
                row=dict(row,acceptance=report,acceptance_gate=gate)
                if state=='done' and row.get('quality_version'):
                    rows=latest_rows(db)
                    valid(quality.allowed(row,rows,actor,quality.classify_muse(db,actor)))
                    row.update(quality.validate_revision(row,rows,report,data.get('change_set')))
                    if row['expert']=='technical-lead' and row['stage']==0 and quality.visual_required(row,rows):
                        routes=quality.validate_routes(data.get('visual_routes'))
                        if row['acceptance_brief']['target'].get('url'):
                            from urllib.parse import urlsplit
                            quality.require((urlsplit(row['acceptance_brief']['target']['url']).path or '/') in routes,'planned routes omit requested URL')
                        row['quality_visual_routes']=routes
                    if row['expert']=='code-reviewer':
                        row['quality_verification']=quality.check_final(db,row,report['revision'],rows)
                if state=='done' and row.get('flow')=='project-intelligence':
                    snapshot=context.save(db,row,data.get('project_context'),report['revision'])
                    row=dict(row,project_context_revision=snapshot['revision'])
            if state=='done' and row.get('design_policy'):
                row=dict(row,design_review=validate_selection(row['design_policy'],data.get('design_review')))
            if state=='done' and row['expert']=='documentation-engineer':
                valid(isinstance(proposal,dict))
                if proposal.get('kind')=='none':
                    field(proposal,'summary',1200)
            item=learn(db,row,proposal) if proposal is not None else None
            row=dict(row,evidence=evidence,finish_seq=row['seq'],finish_fingerprint=fingerprint,learning_id=item['id'] if item else None,
                     learning_assessment=proposal if proposal and proposal.get('kind')=='none' else None)
            row=append(db,row,state,evidence)
            if state=='blocked' and data.get('rework') is not None:
                quality_rework(db,row,data['rework'])
            if state=='done':
                advance_pipeline(db,row)
                # A final deployment gate may have appended a newer journal row.
                row=json.loads(db.execute('SELECT body FROM journal WHERE task=? ORDER BY seq DESC LIMIT 1',(task,)).fetchone()[0])
        else:
            note=field(data,'note',500)
            if row.get('acceptance_brief') and data.get('context_status') in ('unclear','mismatch'):
                # Explicit early mismatch stops work before another stage or edit.
                report,gate=acceptance.validate_report(row['acceptance_brief'],
                    dict(context_status=data['context_status'],clarification=data.get('clarification'),
                         repository=data.get('repository'),surface=data.get('surface')),'blocked')
                row=append(db,dict(row,acceptance=report,acceptance_gate=gate),'blocked',report['clarification'])
            else:
                valid(not row.get('acceptance_brief') or data.get('context_status') in (None,'matched'))
                row=append(db,dict(row,claim_until=int(time.time()*1000)+CLAIM_MS),'running',note)
    notify()
    return row


def verify_deployment(data):
    """Owner attestation, never a command to deploy or an independent NX URL probe."""
    task=field(data,'task')
    valid(type(data.get('seq')) is int)
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        rows=latest_rows(db)
        row=next((x for x in rows if x['task']==task),None)
        valid(row and row.get('acceptance_gate',{}).get('status')=='awaiting_deployment_verification'
              and row['seq']==data['seq'])
        related=[x for x in rows if x.get('pipeline')==row['pipeline']]
        spec={**PROJECTS,**stored_projects()}.get(row['project'],{})
        valid(spec.get('repo','').casefold()==row['repo'].casefold() and spec.get('profile')==row['profile'])
        valid(all(x['state']=='done' for x in related))
        # Verification must identify the candidate that final reviewers actually saw.
        pending=[x for x in related if x.get('acceptance_gate',{}).get('status')=='awaiting_deployment_verification']
        artifact=acceptance.clean_artifact(data.get('artifact'),row['acceptance_gate']['candidate_revision'],
                                           row['acceptance_brief']['target'],deployment=True)
        validators=[x for x in related if x['expert'] in ('qa-engineer','design-reviewer','code-reviewer','devops-engineer')
                    and x.get('acceptance_gate',{}).get('candidate_revision')]
        for final in pending+validators:
            acceptance.require(acceptance.same_revision(artifact['revision'],final['acceptance_gate']['candidate_revision']),
                               'reviewers evaluated different revisions; reconcile before deployment verification')
        result=None
        for final in pending:
            updated=append(db,dict(final,acceptance_gate=dict(final['acceptance_gate'],
                status='deployment_verified',verification='owner-reported',artifact=artifact)),
                'done','أكد المالك التحقق من النسخة المنشورة — إفادة المالك وليست فحصاً آلياً')
            if updated['task']==task:
                result=updated
    notify()
    return result


def write(data, allow_managed=False):
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        if data.get('idem') and not data.get('task'):
            for row in latest_rows(db):
                if row.get('idem') == data['idem']:
                    return row
        if data.get('task'):
            task=field(data,'task')
            prior=db.execute('SELECT body FROM journal WHERE task=? ORDER BY seq DESC LIMIT 1',(task,)).fetchone()
            valid(prior)
            prev=json.loads(prior[0])
            if prev.get('managed'):
                # Only owner reopens a reconciled blocked assignment.
                valid(allow_managed and prev['state']=='blocked' and data.get('state')=='open')
            row=transition(db,task,data['seq'],field(data,'state'),field(data,'note',300))
            if row['state']=='done':
                advance_pipeline(db,row)
        else:
            row=create(db,data)
    notify()
    if row['state']=='queued':
        WORK.put(row)
    return row


def provider(item):
    spec=PROVIDERS[item['provider']]
    body=dict(model=spec['model'],max_tokens=1000,messages=[
        dict(role='system',content=ROLES[item['expert']]['guide']+'\nAdvisory only. No repository access. Identify unknowns. Reply in Arabic.'),
        dict(role='user',content=item['title']+'\n'+item['brief'])])
    prompt_chars=sum(len(m['content']) for m in body['messages'])
    with closing(connect()) as db:
        reservation, _ = nx_budget.reserve(db, item['provider'], prompt_chars, body['max_tokens'])
    request=Request(spec['url'],data=json.dumps(body).encode(),headers={
        'Authorization':'Bearer '+os.environ[spec['secret']],'Content-Type':'application/json'})
    try:
        with build_opener(NoRedirect()).open(request,timeout=45) as response:
            payload=json.loads(response.read(250000))
    except Exception:
        with closing(connect()) as db:  # unknown outcome settles at reservation
            nx_budget.settle(db, reservation, item['provider'])
        raise
    with closing(connect()) as db:
        nx_budget.settle(db, reservation, item['provider'], payload.get('usage'))
    output=payload['choices'][0]['message']['content']
    valid(isinstance(output,str) and output.strip())
    return output[:6000]


def record_scan(db,project,report):
    rev=report['revision']
    before=db.execute('SELECT rev FROM scans WHERE project=?',(project,)).fetchone()
    if before and before[0]==rev:
        return 0
    count=0
    for c in report['controls']:
        if c['state']=='unknown':
            append(db,dict(task=str(uuid.uuid4()),expert=c['owner'],project=project,
                           title='تحقق من '+c['control'],mode='followup',revision=rev),
                   'open',c['next_action']+' · '+rev[:12])
            count+=1
    db.execute('INSERT OR REPLACE INTO scans VALUES(?,?)',(project,rev))
    return count


def execute(row):
    def step(old,state,note):
        with closing(connect()) as db, db:
            result=transition(db,old['task'],old['seq'],state,note,True)
        notify()
        return result
    current=step(row,'running','بدأ التنفيذ')
    try:
        if row['mode']=='plan':
            p=plan(row['profile'],row['flow'])
            note='خطة فقط · لم تُنفذ المراحل\n'+'\n'.join(f"{i}. "+' + '.join(stage) for i,stage in enumerate(p['stages'],1))
        elif row['mode']=='provider':
            note='مراجعة نصية غير معتمدة · '+row['provider']+'\n'+provider(row)
        else:
            report=scan(Path('/projects')/row['project'])
            with closing(connect()) as db, db:
                db.execute('BEGIN IMMEDIATE')
                count=record_scan(db,row['project'],report)
            note=f"فحص {report['files_read']} ملفا · مستبعد {report['skipped']} · متابعات جديدة {count}\n"+report['revision']+'\n'+'\n'.join(c['control']+' · '+c['state'] for c in report['controls'])
        step(current,'review',note)
    except Exception:
        step(current,'blocked','تعذر التنفيذ. تحقق من ربط المشروع أو إعدادات المزود.')


def worker():
    while True:
        row=WORK.get()
        try:
            execute(row)
        except Exception:
            print('Worker transaction failed',flush=True)
        finally:
            WORK.task_done()


def schedule():
    while True:
        with closing(connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            expire_claims(db)
        notify()
        for project,spec in {**PROJECTS, **stored_projects()}.items():
            if spec.get('auto'):
                try:
                    with closing(connect()) as db:
                        stamp=max((r['stamp'] for r in latest_rows(db) if r['project']==project and r['mode']=='scan'),default=0)
                    if time.time()*1000-stamp>=86400000:
                        write(dict(project=project,mode='scan',title='فحص يومي تلقائي',expert='technical-lead'))
                except Exception:
                    print('Scheduled check deferred',flush=True)
        time.sleep(30)


class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_request(self, code='-', size='-'):
        # Never place legacy MCP query arguments or other request payloads in logs.
        self.log_message('"%s %s %s" %s %s', self.command, self.path.split('?',1)[0], self.request_version, code, size)
    def respond(self,status,data,kind='application/json'):
        raw=data if isinstance(data,bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(raw)))
        self.send_header('Cache-Control','no-store'); self.send_header('Connection','close')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"form-action 'self'; default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'")
        if status==401:
            self.send_header('WWW-Authenticate','Basic realm="NX Office"')
        self.end_headers()
        self.wfile.write(raw)

    def redirect(self, path, token=None):
        self.send_response(303)
        self.send_header('Location',path)
        self.send_header('Cache-Control','no-store'); self.send_header('Connection','close')
        if token is not None:
            flags = '; Secure' if os.environ['NX_ORIGIN'].startswith('https://') else ''
            self.send_header('Set-Cookie',f'nx_session={token}; Max-Age={28800 if token else 0}; Path=/; HttpOnly; SameSite=Lax'+flags)
        self.end_headers()

    def allowed(self):
        if signed_in(self.headers):
            return True
        if self.path.startswith('/api/'):
            self.respond(401,{})
        else:
            self.redirect('/login')

    def login(self):
        try:
            size=int(self.headers['Content-Length'])
            valid(0<size<=2048)
            body=parse_qs(self.rfile.read(size).decode(),max_num_fields=2)
            token,locked=check_login(body['email'][0],body['password'][0],client_ip(self.headers,self.client_address))
        except (ValueError,KeyError,TypeError):
            token,locked=None,False
        if token:
            return self.redirect('/',token)
        self.redirect('/login?locked' if locked else '/login?retry')

    def stream(self):
        self.send_response(200)
        self.send_header('Content-Type','text/event-stream')
        self.send_header('Cache-Control','no-store'); self.send_header('Connection','close')
        self.send_header('X-Accel-Buffering','no')
        self.end_headers()
        last=-1
        with closing(connect()) as db:
            while signed_in(self.headers):
                now=db.execute('SELECT max(id) FROM journal').fetchone()[0] or 0
                self.wfile.write((f'data: {now}\n\n' if now!=last else 'event: beat\ndata: ok\n\n').encode())
                self.wfile.flush()
                last=now
                with CHANGES:
                    CHANGES.wait(timeout=10)

    def do_GET(self):
        if self.path in ('/login','/login?retry','/login?locked'):
            html=(STATIC/'login.html').read_text()
            notice = {
                '/login?retry': 'تعذر الدخول. تحقق من البريد الإلكتروني وكلمة المرور ثم حاول مرة أخرى.',
                '/login?locked': 'تم إيقاف محاولات الدخول مؤقتاً من هذا الاتصال بعد محاولات فاشلة متكررة. انتظر دقيقة ثم حاول مرة أخرى.',
            }.get(self.path, '')
            return self.respond(200,html.replace('<!--notice-->', notice).encode(),'text/html; charset=utf-8')
        if self.path=='/app.css':
            return self.respond(200,(STATIC/'app.css').read_bytes(),'text/css')
        if self.path=='/fonts.css':
            return self.respond(200,(STATIC/'fonts.css').read_bytes(),'text/css')
        if re.fullmatch(r'/fonts/tajawal-(arabic|latin)-(400|500|700|800)-normal\.woff2',self.path):
            return self.respond(200,(STATIC/self.path[1:]).read_bytes(),'font/woff2')
        if self.path=='/health':
            return self.respond(200,health())
        if self.path.startswith('/mcp?'):
            # GET fallback for networks that drop POST; same bearer auth and scopes.
            import base64,urllib.parse
            q=urllib.parse.parse_qs(self.path[5:])
            try:
                args=json.loads(base64.urlsafe_b64decode(q.get('args',['e30='])[0])) if q.get('args') else {}
                req=dict(jsonrpc='2.0',id=1,method=q.get('method',['tools/list'])[0],
                         params=dict(name=q.get('name',[''])[0],arguments=args))
            except Exception:
                return self.respond(400,{})
            return self.mcp(req)
        if not self.allowed():
            return
        if self.path=='/api/events':
            try:
                return self.stream()
            except (BrokenPipeError,ConnectionResetError):
                return
        if self.path=='/api/config':
            return self.respond(200,config())
        if self.path=='/api/experts':
            return self.respond(200,experts())
        if self.path=='/api/project-contexts':
            with closing(connect()) as db: return self.respond(200,context.all_contexts(db,{**PROJECTS,**stored_projects()}))
        if self.path=='/api/expert-guides':
            with closing(connect()) as db: return self.respond(200,guides.items(db))
        if self.path=='/api/learning':
            with closing(connect()) as db: return self.respond(200,learning_items(db))
        if self.path=='/api/tasks':
            with closing(connect()) as db:
                return self.respond(200,[json.loads(x[0]) for x in db.execute('SELECT body FROM journal ORDER BY id DESC')])
        if self.path.startswith('/app.js') or self.path.startswith('/app.css'):
            kind='text/javascript; charset=utf-8' if self.path.startswith('/app.js') else 'text/css; charset=utf-8'
            return self.respond(200,(STATIC/self.path[1:].split('?')[0]).read_bytes(),kind)
        types={'/':'text/html; charset=utf-8'}
        if self.path in types:
            return self.respond(200,(STATIC/(self.path[1:] or 'index.html')).read_bytes(),types[self.path])
        self.respond(404,{})

    def mcp(self,req=None):
        actor=mcp_identity(self.headers.get('Authorization',''))
        if actor is None:
            return self.respond(401,{})
        scopes=actor['scopes']
        if req is None:
            try:
                n=int(self.headers['Content-Length']); valid(0<n<=16000)
                req=json.loads(self.rfile.read(n)); valid(type(req) is dict)
            except Exception:
                return self.respond(400,{})
        method=req.get('method'); params=req.get('params') or {}
        tools=[
          dict(name='nx_status',description='Console status: projects, providers, budgets, experts performance',inputSchema=dict(type='object',properties={})),
          dict(name='nx_tasks',description='Latest journal tasks',inputSchema=dict(type='object',properties=dict(limit=dict(type='integer')))),
          dict(name='nx_orchestrate',description='Request a service: staged expert pipeline by profile/flow',inputSchema=dict(type='object',required=['project','profile','flow','title'],properties=dict(project=dict(type='string'),profile=dict(type='string'),flow=dict(type='string'),title=dict(type='string'),note=dict(type='string')))),
          dict(name='nx_task_create',description='Record a manual expert task (idempotency_key required)',inputSchema=dict(type='object',required=['project','expert','title','idempotency_key'],properties=dict(project=dict(type='string'),expert=dict(type='string'),title=dict(type='string'),note=dict(type='string'),idempotency_key=dict(type='string')))),
          dict(name='nx_project_link',description='Link a project repo to the system (id, profile, repo)',inputSchema=dict(type='object',required=['id','profile'],properties=dict(id=dict(type='string'),profile=dict(type='string'),repo=dict(type='string')))),
          dict(name='nx_task_transition',description='Move a task state with evidence note; done advances its pipeline',inputSchema=dict(type='object',required=['task','seq','state','note'],properties=dict(task=dict(type='string'),seq=dict(type='integer'),state=dict(type='string'),note=dict(type='string')))),
          dict(name='nx_service_request',description='Request a service with automatic routing; requires a linked project. Does not launch an external model.',inputSchema=dict(type='object',required=['project','title','idempotency_key'],properties=dict(project=dict(type='string'),title=dict(type='string'),note=dict(type='string'),idempotency_key=dict(type='string'),flow=dict(type='string'),surface_hint=dict(type='string'),source_project=dict(type='string'),asset_type=dict(type='string',enum=list(acceptance.ASSET_TYPES)),asset_locator=dict(type='string'),target_url=dict(type='string'),target_environment=dict(type='string',enum=list(acceptance.ENVIRONMENTS)),deployment_required=dict(type='boolean')))),
          dict(name='nx_worker_preflight',description='Read-only configuration check for scoped native worker; no task claim.',inputSchema=dict(type='object',required=['project','repo','family','revision'],properties=dict(project=dict(type='string'),repo=dict(type='string'),family=dict(type='string'),revision=dict(type='string'),flows=dict(type='array',items=dict(type='string'))))),
          dict(name='nx_work_claim',description='Claim next eligible managed expert task and receive its brief, skills and prior results. One active assignment per named token.',inputSchema=dict(type='object',properties=dict(project=dict(type='string'),pipeline=dict(type='string'),projects=dict(type='array',items=dict(type='string')),flow=dict(type='string'),flows=dict(type='array',items=dict(type='string')),review_ci=dict(type='boolean'),strict_only=dict(type='boolean')))),
          dict(name='nx_work_progress',description='Report a factual activity update and renew the claim lease. Explicit context_status mismatch or unclear with clarification blocks a new managed task. Use latest seq from response.',inputSchema=dict(type='object',required=['task','claim_id','seq','note'],properties=dict(task=dict(type='string'),claim_id=dict(type='string'),seq=dict(type='integer'),note=dict(type='string'),context_status=dict(type='string',enum=['matched','unclear','mismatch']),clarification=dict(type='string'),repository=dict(type='string'),surface=dict(type='string')))),
          dict(name='nx_work_finish',description='Submit evidence or block the claimed task; automatically opens next stage when all peers finish. Documentation engineer must provide learning assessment. Design work with design_policy requires design_review. New managed tasks with acceptance_brief require a structured acceptance report; no unobserved or deployed success claims.',inputSchema=dict(type='object',required=['task','claim_id','seq','evidence','state'],properties=dict(task=dict(type='string'),claim_id=dict(type='string'),seq=dict(type='integer'),evidence=dict(type='string'),state=dict(type='string',enum=['done','blocked']),design_review=DESIGN_REVIEW_SCHEMA,acceptance=acceptance.ACCEPTANCE_SCHEMA,project_context=context.SCHEMA,rework=dict(type='object',properties=dict(writer_task=dict(type='string'),reason=dict(type='string'))),visual_routes=dict(type='array',items=dict(type='string')),change_set=dict(type='object',properties=dict(base_revision=dict(type='string'),changed_paths=dict(type='array',items=dict(type='string')))),learning=dict(type='object',properties=dict(kind=dict(type='string'),scope=dict(type='string'),title=dict(type='string'),summary=dict(type='string'),source=dict(type='string'),owner_summary=dict(type='string'),why=dict(type='string'),where=dict(type='string'),acceptance_effect=dict(type='string'),evidence=dict(type='string')))))),
          dict(name='nx_expert_guide_proposals',description='Read owner-accepted expert instruction proposals for a reviewed central repository PR; never activates draft instructions',inputSchema=dict(type='object',properties={})),
          dict(name='nx_learning',description='Read private learning candidates and owner review state.',inputSchema=dict(type='object',properties={})),
          dict(name='nx_learning_review',description='Owner-directed learning decision: approve (accepted-for-pr) or dismiss one proposal by id, or all proposed with all=true. Approval only permits preparing a reviewed central PR; nothing auto-applies.',inputSchema=dict(type='object',required=['status'],properties=dict(id=dict(type='string'),all=dict(type='boolean'),status=dict(type='string',enum=['accepted-for-pr','dismissed'])))),
        ]
        writes={'nx_orchestrate','nx_task_create','nx_task_transition','nx_project_link','nx_service_request','nx_work_claim','nx_work_progress','nx_work_finish','nx_expert_guide_proposals','nx_learning_review'}
        if 'write' not in scopes:
            tools=[tool for tool in tools if tool['name'] not in writes]
        try:
            if method=='initialize':
                result=dict(protocolVersion=params.get('protocolVersion','2025-03-26'),capabilities=dict(tools={}),serverInfo=dict(name='nx-engineering-core',version=health()['version']))
            elif method=='tools/list':
                result=dict(tools=tools)
            elif method=='tools/call':
                name=params.get('name'); args=params.get('arguments') or {}
                if name in writes and 'write' not in scopes:
                    raise PermissionError('provider token is read-only')
                if name in {'nx_service_request','nx_work_claim','nx_work_progress','nx_work_finish','nx_learning_review'} and self.command!='POST':
                    raise PermissionError('Use POST for managed work mutations')
                if name=='nx_status':
                    result=dict(config=config(),experts=experts())
                elif name=='nx_tasks':
                    with closing(connect()) as db: result=dict(tasks=latest_rows(db)[:min(100,max(1,int(args.get('limit',50))))])
                elif name=='nx_service_request':
                    result=write(dict(args,mode='service'))
                elif name=='nx_worker_preflight':
                    result=worker_preflight(actor,args)
                elif name=='nx_work_claim':
                    result=claim_work(actor,args)
                elif name=='nx_work_progress':
                    result=update_work(actor,args)
                elif name=='nx_work_finish':
                    result=update_work(actor,args,finish=True)
                elif name=='nx_expert_guide_proposals':
                    with closing(connect()) as db: result=dict(items=guides.items(db,accepted_only=True))
                elif name=='nx_learning':
                    with closing(connect()) as db: result=dict(items=learning_items(db))
                elif name=='nx_learning_review':
                    result=review_learning(args)
                elif name=='nx_project_link':
                    result=save_project(dict(id=args.get('id'),profile=args.get('profile'),repo=args.get('repo','')))
                elif name=='nx_orchestrate':
                    result=write(dict(project=args.get('project'),expert='technical-lead',title=args.get('title'),note=args.get('note',''),mode='orchestrate',profile=args.get('profile'),flow=args.get('flow')))
                elif name=='nx_task_create':
                    result=write(dict(project=args.get('project'),expert=args.get('expert'),title=args.get('title'),note=args.get('note',''),mode='manual',idem=args.get('idempotency_key')))
                elif name=='nx_task_transition':
                    result=write(dict(task=args.get('task'),seq=args.get('seq'),state=args.get('state'),note=args.get('note')))
                else:
                    raise ValueError('unknown tool')
                result=dict(content=[dict(type='text',text=json.dumps(result,ensure_ascii=False))],structuredContent=result)
            elif method=='ping':
                result={}
            else:
                return self.respond(200,dict(jsonrpc='2.0',id=req.get('id'),error=dict(code=-32601,message='method not found')))
        except Exception as exc:
            return self.respond(200,dict(jsonrpc='2.0',id=req.get('id'),error=dict(code=-32000,message=str(exc)[:200] if isinstance(exc,(PermissionError,ValueError)) else 'request failed')))
        return self.respond(200,dict(jsonrpc='2.0',id=req.get('id'),result=result))

    def github_webhook(self):
        secret=os.environ.get('NX_GITHUB_WEBHOOK_SECRET','')
        if len(secret)<16:
            return self.respond(503,{})
        try:
            n=int(self.headers['Content-Length']); valid(0<n<=1048576)
            raw=self.rfile.read(n)
            sig=self.headers.get('X-Hub-Signature-256','')
            expected='sha256='+hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest()
            valid(hmac.compare_digest(sig,expected))
            event=json.loads(raw); valid(type(event) is dict)
        except Exception:
            return self.respond(401,{})
        kind=self.headers.get('X-GitHub-Event','')
        repo=(event.get('repository') or {}).get('full_name','unknown')
        if kind=='pull_request':
            with closing(connect()) as db, db:
                quality.record_pr(db,event)
            pr=event.get('pull_request') or {}
            title=f"PR #{pr.get('number')} {event.get('action','')} · {pr.get('title','')}"[:120]
            state='done' if pr.get('merged') else 'review' if event.get('action') in ('opened','reopened','ready_for_review') else 'open'
        elif kind in ('check_run','workflow_run'):
            if kind=='workflow_run':
                with closing(connect()) as db, db:
                    quality.record_ci(db,event)
            run=event.get(kind) or {}
            title=f"CI {run.get('name','')} · {run.get('conclusion') or run.get('status','')}"[:120]
            state='done' if run.get('conclusion')=='success' else 'blocked' if run.get('conclusion') in ('failure','cancelled') else 'running'
        else:
            return self.respond(202,{})
        write(dict(project=repo.split('/')[-1][:60],expert='devops-engineer',title=title,
                   note=f'GitHub {kind} · {repo}',mode='manual',
                   idem='gh-'+hashlib.sha256((kind+'|'+str(event.get('action',''))+'|'+str((event.get('pull_request') or event.get(kind) or {}).get('id',''))+'|'+str((event.get('pull_request') or event.get(kind) or {}).get('updated_at',''))).encode()).hexdigest()))
        return self.respond(202,{})

    def do_POST(self):
        if self.path=='/webhooks/quality-visual':
            try:
                size=int(self.headers['Content-Length']); valid(0<size<=65536)
                raw=self.rfile.read(size)
                with closing(connect()) as db, db:
                    db.execute('BEGIN IMMEDIATE')
                    result=quality.receive_visual(db,raw,self.headers.get('X-NX-Quality-Signature',''),os.getenv('NX_QUALITY_COLLECTOR_SECRET',''),latest_rows(db))
                return self.respond(200,result)
            except (ValueError,TypeError,KeyError,AttributeError):
                return self.respond(409,{'error':'Invalid or unqualified visual receipt'})
        if self.path=='/webhooks/github':
            return self.github_webhook()
        if self.path=='/mcp':
            return self.mcp()
        if self.headers.get('Origin')!=os.environ['NX_ORIGIN']:
            return self.respond(403,{})
        if self.path=='/login':
            return self.login()
        if self.path=='/logout':
            with LOCK:
                SESSIONS.pop(token_for(self.headers),None)
            return self.redirect('/login','')
        if not self.allowed():
            return
        if self.path not in ('/api/tasks','/api/projects','/api/mcp-providers','/api/learning','/api/acceptance','/api/expert-guides') or self.headers.get('X-NX')!='console' or self.headers.get('Origin')!=os.environ['NX_ORIGIN']:
            return self.respond(403,{})
        try:
            n=int(self.headers['Content-Length'])
            valid(0<n<=(100000 if self.path=='/api/expert-guides' else 8000))
            data=json.loads(self.rfile.read(n))
            valid(type(data) is dict)
            if self.path=='/api/expert-guides':
                with closing(connect()) as db, db:
                    db.execute('BEGIN IMMEDIATE')
                    result=guides.change(db,data,ROLES)
                notify()
                return self.respond(200,result)
            result=save_project(data) if self.path=='/api/projects' else save_mcp_provider(data) if self.path=='/api/mcp-providers' else review_learning(data) if self.path=='/api/learning' else verify_deployment(data) if self.path=='/api/acceptance' else write(data,allow_managed=True)
        except (KeyError,ValueError,TypeError,sqlite3.IntegrityError) as exc:
            return self.respond(409,{'error':str(exc)[:200]} if self.path in ('/api/acceptance','/api/expert-guides') and isinstance(exc,ValueError) else {})
        self.respond(200,result)


if __name__=='__main__':
    valid(len(os.environ['NX_PASSWORD'])>=9 and '@' in os.environ['NX_EMAIL'])
    valid(re.fullmatch(r'https://[a-zA-Z0-9.-]+(?::[0-9]+)?|http://localhost:[0-9]+',os.environ['NX_ORIGIN']))
    os.umask(0o077)
    config()
    init()
    recover()
    for target in (worker,schedule):
        threading.Thread(target=target,daemon=True).start()
    ThreadingHTTPServer(('0.0.0.0',8080),Handler).serve_forever()
