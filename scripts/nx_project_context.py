"""Validated provider-reported repository context, private and revision-bound."""
import json
import re
import time

SECTIONS=('architecture','business_workflows','data_and_tenancy','interfaces','design_identity',
          'operations','tests_and_quality','local_instructions','reusable_assets','unknowns')


def init(db):
    db.execute('CREATE TABLE IF NOT EXISTS project_contexts (project TEXT PRIMARY KEY, body TEXT NOT NULL)')


def require(ok,msg):
    if not ok: raise ValueError('project context: '+msg)


def field(data,key,limit):
    value=data.get(key)
    require(isinstance(value,str) and 0<len(value.strip())<=limit,'invalid '+key)
    return value.strip()


def save(db,row,report,revision):
    require(isinstance(report,dict),'structured report required')
    repo=field(report,'repository',200)
    require(repo.casefold()==row['repo'].casefold(),'wrong linked repository')
    rev=field(report,'revision',64).lower()
    require(re.fullmatch(r'(?:[a-f0-9]{40}|[a-f0-9]{64})',rev) and rev==revision,'revision mismatch')
    sections=report.get('sections')
    require(isinstance(sections,dict) and set(sections)==set(SECTIONS),'all context sections required')
    clean={}
    for k,v in sections.items():
        require(isinstance(v,dict),'invalid section '+k)
        state=v.get('state')
        require(state in ('observed','unknown','not-applicable'),'invalid evidence state')
        paths=v.get('paths')
        require(isinstance(paths,list) and len(paths)<=16,'invalid evidence paths')
        for p in paths:
            require(isinstance(p,str) and 0<len(p)<=300 and not p.startswith(('/','\\')) and '..' not in p.split('/') and '\\' not in p,'invalid relative evidence path')
        require(state!='observed' or bool(paths),'observed sections require evidence paths')
        clean[k]=dict(state=state,summary=field(v,'summary',1100),paths=paths)
    result=dict(project=row['project'],repository=repo,revision=rev,sections=clean,
                verification='provider-reported',task=row['task'],executor=row.get('executor_name',''),stamp=int(time.time()*1000))
    db.execute('INSERT OR REPLACE INTO project_contexts VALUES(?,?)',(row['project'],json.dumps(result,ensure_ascii=False)))
    return result


def get(db,project,repo):
    found=db.execute('SELECT body FROM project_contexts WHERE project=?',(project,)).fetchone()
    if not found:return None
    result=json.loads(found[0])
    return result if result['repository'].casefold()==(repo or '').casefold() else None


def all_contexts(db,projects):
    return {k:v for k,p in projects.items() if (v:=get(db,k,p.get('repo') or ''))}


SCHEMA=dict(type='object',required=['repository','revision','sections'],properties=dict(
    repository=dict(type='string'),revision=dict(type='string'),
    sections=dict(type='object',required=list(SECTIONS),properties={k:dict(type='object',
      required=['state','summary','paths'],properties=dict(state=dict(type='string',enum=['observed','unknown','not-applicable']),
      summary=dict(type='string'),paths=dict(type='array',items=dict(type='string')))) for k in SECTIONS})))
