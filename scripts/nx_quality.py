"""Deterministic execution policy; never treats a model's text as verified CI."""
import hashlib
import hmac
import json
import os
import re
import time

WRITERS = {'frontend-engineer','backend-engineer','documentation-engineer'}
REVIEWERS = {'code-reviewer','design-reviewer','qa-engineer'}
FAMILIES = ('codex','claude','muse','other')
MODES = ('execute','review','both')
VERSION = 1


def require(condition, message):
    if not condition:
        raise ValueError('quality: '+message)


def enforced(project, flow):
    # Explicit rollout selection only affects newly created tasks; existing strict
    # requests cannot be downgraded by changing the environment.
    selected=os.getenv('NX_QUALITY_PROJECTS','*').split(',')
    return flow!='project-intelligence' and ('*' in selected or project in selected)


def access(role):
    return 'review' if role in REVIEWERS else 'write' if role in WRITERS else 'read'


def stages(groups):
    # All reviewers must see the final candidate, including documentation.
    reviewers=[r for group in groups for r in group if r in REVIEWERS]
    groups=[[r for r in group if r not in REVIEWERS] for group in groups]
    groups=[g for g in groups if g]
    reviewers=list(dict.fromkeys(reviewers+['code-reviewer']))
    # Final code reviewer runs after all other checks.
    peers=[r for r in reviewers if r!='code-reviewer']
    return groups+([peers] if peers else [])+[['code-reviewer']]


def init(db):
    db.execute('CREATE TABLE IF NOT EXISTS executor_profiles (id TEXT PRIMARY KEY, family TEXT, mode TEXT, last_poll INTEGER, projects TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS quality_ci (repo TEXT, revision TEXT, name TEXT, run INTEGER, updated TEXT, conclusion TEXT, PRIMARY KEY(repo,revision,name))')
    db.execute('CREATE TABLE IF NOT EXISTS quality_pr (repo TEXT, number INTEGER, revision TEXT, state TEXT, updated TEXT, PRIMARY KEY(repo,number))')
    db.execute('CREATE TABLE IF NOT EXISTS visual_receipts (pipeline TEXT, revision TEXT, body TEXT, PRIMARY KEY(pipeline,revision))')


def profile(db, actor):
    if not actor.get('named'):
        return {}
    r=db.execute('SELECT family,mode FROM executor_profiles WHERE id=?',(actor['id'],)).fetchone()
    return dict(family=r[0],mode=r[1]) if r else {}


def classify_muse(db, actor):
    """Auto-classify a named Muse provider (e.g. "Muse NX") on claim.

    Such a provider was previously left unclassified, so every strict task
    was filtered out and claim only reported that nothing was claimable.
    Persist family=muse/mode=both so the classification is visible in
    executor_profiles and survives restarts; other providers are untouched
    and still need owner classification.
    """
    if not actor.get('named') or 'muse' not in str(actor.get('name','')).casefold():
        return profile(db, actor)
    db.execute("INSERT INTO executor_profiles VALUES (?,?,?,NULL,NULL) "
               "ON CONFLICT(id) DO UPDATE SET family='muse',mode='both'",
               (actor['id'],'muse','both'))
    return dict(family='muse',mode='both')


def actors(row, rows):
    related=[x for x in rows if x.get('pipeline')==row.get('pipeline')]
    return {x.get('executor_family') for x in related if x.get('quality_access')=='write' and x.get('executor_family')} | {f for x in related for f in x.get('quality_prior_authors',[])}


def sole_muse(authors, family):
    """True when Muse is the only authoring family in the pipeline."""
    return family=='muse' and bool(authors) and authors<={'muse'}


def allowed(row, rows, actor, prof):
    if not row.get('quality_version'):
        return True
    if not prof or prof['family'] not in FAMILIES or prof.get('mode') not in MODES:
        return False
    # Muse is a full executor: execute/both may author strict changes.
    # "other" cannot establish model independence for review. Review stays
    # family-independent, except that Muse may review its own pipeline when
    # it is the sole executor family (recorded honestly as executor_family
    # muse, never relabelled as another family).
    mode=row['quality_access']
    if mode=='review':
        authors=actors(row,rows)
        return (prof['mode'] in ('review','both') and prof['family']!='other'
                and (prof['family'] not in authors or sole_muse(authors,prof['family'])))
    return prof['mode'] in ('execute','both')


def compatible(row, rows):
    active=[x for x in rows if x.get('managed') and x['repo'].casefold()==row['repo'].casefold() and x['state'] in ('running','blocked')]
    if not active:
        return True
    if not row.get('quality_version') or row.get('quality_access')=='write':
        return False
    # Only same pipeline, same stage, non-writing peers can overlap.
    return all(x.get('quality_version') and x.get('quality_access')!='write' and x['state']=='running'
               and x.get('pipeline')==row['pipeline'] and x.get('stage')==row['stage'] for x in active)


def prior_revision(row, rows):
    previous=[x for x in rows if x.get('pipeline')==row['pipeline'] and x.get('state')=='done' and x.get('quality_revision') and x['stage']<=row['stage']]
    writes=[x for x in previous if x.get('quality_access')=='write']
    if row.get('quality_repair_base') and not any(x['stage']==row['stage'] for x in writes):
        return row['quality_repair_base']
    return max(writes or previous,key=lambda x:(x['stage'],x['stamp']))['quality_revision'] if previous else None


def validate_revision(row, rows, result, raw):
    sha=result['revision']
    previous=prior_revision(row,rows)
    if row['quality_access']=='write':
        require(isinstance(raw,dict), 'writer must submit a base revision and changed paths')
        base=raw.get('base_revision')
        require(previous is not None and base==previous,'writer base does not match accepted candidate')
        paths=raw.get('changed_paths')
        require(isinstance(paths,list) and len(paths)<=200 and all(isinstance(p,str) and 0<len(p)<=300 and not p.startswith(('/','\\')) and '..' not in p.split('/') for p in paths),'invalid changed paths')
        require(bool(paths)==(sha!=base),'changed paths must match candidate change')
        return dict(quality_revision=sha,quality_base_revision=base,quality_changed_paths=paths)
    require(previous is None or sha==previous,'review/advisory must inspect the same accepted Git revision')
    return dict(quality_revision=sha)


def record_ci(db, event):
    # Only invoked after authenticating the GitHub webhook. Workflow runs,
    # unlike arbitrary model reports, are tied to GitHub's actual head SHA.
    r=event.get('workflow_run') or {}
    repo=(event.get('repository') or {}).get('full_name','').casefold()
    sha=r.get('head_sha','')
    name=r.get('name','')
    run=r.get('id')
    updated=r.get('updated_at','')
    conclusion=r.get('conclusion') if r.get('status')=='completed' else 'pending'
    if not (re.fullmatch(r'[a-z0-9_.-]+/[a-z0-9_.-]+',repo) and re.fullmatch(r'[a-f0-9]{40}',sha) and isinstance(name,str) and 0<len(name)<=200 and type(run)is int and isinstance(updated,str) and updated and isinstance(conclusion,str)):
        return
    db.execute('INSERT INTO quality_ci VALUES (?,?,?,?,?,?) ON CONFLICT(repo,revision,name) DO UPDATE SET run=excluded.run,updated=excluded.updated,conclusion=excluded.conclusion WHERE excluded.updated>quality_ci.updated OR (excluded.updated=quality_ci.updated AND excluded.run>=quality_ci.run)',(repo,sha,name,run,updated,conclusion))


def record_pr(db,event):
    p=event.get('pull_request') or {}
    repo=(event.get('repository') or {}).get('full_name','').casefold()
    head=p.get('head') or {}
    sha=head.get('sha','')
    number=p.get('number')
    updated=p.get('updated_at','')
    state=p.get('state')
    if not (re.fullmatch(r'[a-z0-9_.-]+/[a-z0-9_.-]+',repo) and re.fullmatch(r'[a-f0-9]{40}',sha) and type(number)is int and isinstance(updated,str) and updated and state in ('open','closed') and (head.get('repo') or {}).get('full_name','').casefold()==repo):
        return
    db.execute('INSERT INTO quality_pr VALUES (?,?,?,?,?) ON CONFLICT(repo,number) DO UPDATE SET revision=excluded.revision,state=excluded.state,updated=excluded.updated WHERE excluded.updated>=quality_pr.updated',(repo,number,sha,state,updated))


def baseline(row,rows):
    if row.get('quality_original_baseline'):
        return row['quality_original_baseline']
    original=next((x.get('quality_original_baseline') for x in rows if x.get('pipeline')==row['pipeline'] and x.get('quality_original_baseline')),None)
    if original: return original
    prior=[x for x in rows if x.get('pipeline')==row['pipeline'] and x.get('quality_base_revision')]
    return min(prior,key=lambda x:x['stage'])['quality_base_revision'] if prior else None


def visual_required(row,rows):
    return any(x.get('acceptance_brief',{}).get('rendered_artifact_required') for x in rows if x.get('pipeline')==row['pipeline'])


def planned_routes(row,rows):
    return next((x['quality_visual_routes'] for x in rows if x.get('pipeline')==row['pipeline'] and x.get('quality_visual_routes')),[])


def validate_routes(raw):
    require(isinstance(raw,list) and 1<=len(raw)<=50 and all(isinstance(r,str) and 1<=len(r)<=400 and r.startswith('/') and not r.startswith('//') and not any(c in r for c in ('?',chr(92))) for r in raw),'explicit actual visual routes required')
    require(len(set(raw))==len(raw),'duplicate planned routes')
    return raw


def receive_visual(db,raw,signature,secret,rows):
    require(len(secret)>=32 and hmac.compare_digest(signature,'sha256='+hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest()),'invalid independent collector signature')
    packet=json.loads(raw)
    require(isinstance(packet,dict),'invalid receipt')
    pipeline=packet.get('pipeline')
    related=[x for x in rows if x.get('pipeline')==pipeline and x.get('quality_version')]
    require(bool(related),'unknown strict pipeline')
    row=related[0]; rev=packet.get('revision')
    require(isinstance(rev,str) and re.fullmatch(r'[a-f0-9]{40}',rev) and rev==prior_revision(dict(row,stage=max(x['stage'] for x in related)),related),'receipt revision differs from current candidate')
    require(packet.get('repository','').casefold()==row['repo'].casefold() and packet.get('base_revision')==baseline(row,related),'receipt repository or baseline mismatch')
    surfaces=packet.get('surfaces')
    require(isinstance(surfaces,list) and 1<=len(surfaces)<=50,'missing browser surfaces')
    require(all(isinstance(x,dict) for x in surfaces),'invalid surfaces')
    require(len({x.get('route') for x in surfaces if isinstance(x.get('route'),str)})==len(surfaces),'duplicate or invalid routes')
    for surface in surfaces:
        require(isinstance(surface,dict) and isinstance(surface.get('route'),str) and surface['route'].startswith('/'),'invalid route')
        sizes=surface.get('viewports')
        require(isinstance(sizes,list) and len(sizes)==2 and all(isinstance(v,dict) for v in sizes) and {v.get('width') for v in sizes}=={390,1440},'mobile and desktop evidence required')
        for v in sizes:
            require(type(v.get('checked')) is int and v['checked']>0 and v.get('overflow') is False and v.get('unreadable')==0 and v.get('unknown_contrast')==0 and v.get('page_errors')==0,'browser quality failed')
            require(all(isinstance(v.get(k),str) and re.fullmatch(r'[a-f0-9]{64}',v[k]) for k in ('before_sha256','after_sha256')),'missing screenshot digests')
    routes=planned_routes(row,related)
    if visual_required(row,related):
        require(routes and set(routes)=={x['route'] for x in surfaces},'receipt must cover every planned actual route')
    target=row.get('acceptance_brief',{}).get('target',{})
    if target.get('url'):
        from urllib.parse import urlsplit
        route=urlsplit(target['url']).path or '/'
        require(any(x['route']==route for x in surfaces),'requested target URL missing from browser evidence')
    db.execute('INSERT OR REPLACE INTO visual_receipts VALUES (?,?,?)',(pipeline,rev,json.dumps(packet)))
    return dict(accepted=True,revision=rev,surfaces=len(surfaces))


def check_final(db,row,revision,rows):
    authors=actors(row,rows)
    # Sole-executor Muse may close its own pipeline; the verification label
    # below then says same-family instead of claiming separated review.
    same_family_muse=sole_muse(authors,row.get('executor_family'))
    require(authors and (row.get('executor_family') not in authors or same_family_muse),
            'independent reviewer must have different owner-registered provider family')
    try:
        names=json.loads(os.getenv('NX_QUALITY_WORKFLOWS','{}')).get(row['repo'].casefold(),[])
    except (ValueError,AttributeError):
        names=[]
    require(isinstance(names,list) and bool(names) and all(isinstance(n,str) and n for n in names),'owner-approved required CI workflow names not configured')
    checks={r[0]:(r[1],r[2]) for r in db.execute('SELECT name,conclusion,run FROM quality_ci WHERE repo=? AND revision=?',(row['repo'].casefold(),revision))}
    require(all(checks.get(n,('',0))[0]=='success' for n in names),'required authenticated GitHub CI receipts missing or failed for candidate')
    pr=db.execute('SELECT number FROM quality_pr WHERE repo=? AND revision=? AND state=?',(row['repo'].casefold(),revision,'open')).fetchone()
    require(pr,'authenticated open PR for exact candidate missing')
    visual=any(x.get('acceptance_brief',{}).get('rendered_artifact_required') for x in rows if x.get('pipeline')==row['pipeline'])
    if visual:
        found=db.execute('SELECT body FROM visual_receipts WHERE pipeline=? AND revision=?',(row['pipeline'],revision)).fetchone()
        require(found,'independent browser receipt missing for candidate')
    return dict(verification='github-ci-and-same-family-muse-review' if same_family_muse else 'github-ci-and-separated-review',
                executor_family=row.get('executor_family'),author_families=sorted(authors),
                ci_runs={n:checks[n][1] for n in names},pull_request=pr[0],visual_receipt=visual)


def poll(db,actor,projects):
    if actor.get('named'):
        db.execute('UPDATE executor_profiles SET last_poll=?,projects=? WHERE id=?',(int(time.time()*1000),json.dumps(projects),actor['id']))

def performance(rows):
    """Verified pipeline outcome counts, not model competence scores."""
    strict=[r for r in rows if r.get('quality_version') and r.get('pipeline')]
    groups={}
    for row in strict:
        groups.setdefault(row['pipeline'],[]).append(row)
    return dict(pipelines=len(groups),
        verified=sum(any(r.get('quality_verification') for r in g) for g in groups.values()),
        blocked=sum(any(r['state']=='blocked' for r in g) for g in groups.values()),
        reworked=sum(any(r.get('quality_attempt',0)>0 for r in g) for g in groups.values()),
        repaired=sum(any(r.get('quality_attempt',0)>0 for r in g) and any(r.get('quality_verification') for r in g) for g in groups.values()))
