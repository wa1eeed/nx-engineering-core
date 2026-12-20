"""HTTP lifecycle for local or Docker CI. Synthetic credentials supplied by test runner."""
import http.client
import json
import os
import time
from urllib.parse import urlencode

origin='http://localhost:8080'
cookie=''
def request(path, data=None, status=200, source=origin):
    global cookie
    conn=http.client.HTTPConnection('127.0.0.1',8080,timeout=10)
    headers={'Cookie':cookie,'Origin':source,'X-NX':'console'}
    body=None
    if data is not None:
        body=urlencode(data) if path=='/login' else json.dumps(data)
    conn.request('GET' if data is None else 'POST',path,body,headers)
    res=conn.getresponse()
    raw=res.read()
    assert res.status==status,(path,res.status,status)
    if res.getheader('Set-Cookie'):
        cookie=res.getheader('Set-Cookie').split(';')[0]
    conn.close()
    return json.loads(raw) if res.getheader('Content-Type')=='application/json' else raw


for _ in range(40):
    try:
        health=request('/health')
        break
    except OSError:
        time.sleep(.5)
assert health['ok'] is True and health['revision'] and health['version'],health
request('/api/tasks',status=401)
request('/login',dict(email='invalid@example.invalid',password='wrong'),303)
request('/api/config',status=401)
request('/login',dict(email=os.environ['NX_EMAIL'],password=os.environ['NX_PASSWORD']),303)
assert cookie
assert b'app.js' in request('/')
assert len(request('/app.js'))>10000
assert 'ibp' in request('/api/config')['profiles']
linked=request('/api/projects',dict(id='ibp',profile='ibp',repo='https://github.com/wa1eeed/nx-ibp.git'))
assert linked['projects']['ibp']['repo_url']=='https://github.com/wa1eeed/nx-ibp',linked
data=dict(project='demo',expert='technical-lead',title='Fixture',mode='manual')
request('/api/tasks',data,403,'https://untrusted.invalid')
request('/api/tasks',dict(data,mode='provider',provider='not-configured'),409)
stream=http.client.HTTPConnection('127.0.0.1',8080,timeout=15)
stream.request('GET','/api/events',headers={'Cookie':cookie})
feed=stream.getresponse()
before=feed.readline()
feed.readline()
assert before.startswith(b'data:')
task=request('/api/tasks',data)
assert feed.readline()!=before
stream.close()
change=dict(task=task['task'],seq=1,state='review',note='fixture')
request('/api/tasks',change)
request('/api/tasks',change,409)
request('/api/tasks',dict(change,seq=2,state='done'))
queued=request('/api/tasks',dict(data,mode='plan',flow='enterprise',profile='ibp'))
for _ in range(40):
    r=next(v for v in request('/api/tasks') if v['task']==queued['task'])
    if r['state']=='review':
        break
    time.sleep(.2)
assert r['state']=='review' and 'enterprise-ux' in r['note'],r

def acceptance_report(row):
    brief=row['acceptance_brief']
    report=dict(repository=brief['target']['repo'],revision='a'*40,surface='/docs',
        context_status='matched',checks=[dict(id=check['id'],status='pass',evidence='Synthetic check '+check['id'])
                                         for check in brief['checks']])
    if brief['target'].get('url'):
        report['target_url']=brief['target']['url']
    if brief['rendered_artifact_required']:
        report['artifact']=dict(environment='local',url='http://localhost:8080/docs',revision='a'*40,
            observed=True,evidence='Synthetic browser')
    return {'acceptance':report}


# Managed service: auto routing + actual named MCP claim, progress and evidence.
assert request('/fonts/tajawal-arabic-700-normal.woff2')[:4]==b'wOF2'
rw=request('/api/mcp-providers',dict(name='Fixture Executor',scopes='write'))['created']['token']
ro=request('/api/mcp-providers',dict(name='Fixture Reader',scopes='read'))['created']['token']
def rpc(token, method, params):
    conn=http.client.HTTPConnection('127.0.0.1',8080,timeout=15)
    conn.request('POST','/mcp',json.dumps(dict(jsonrpc='2.0',id=1,method=method,params=params)),{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    res=conn.getresponse()
    raw=json.loads(res.read())
    assert res.status==200,raw
    conn.close()
    return raw
tools=rpc(ro,'tools/list',{})['result']['tools']
assert 'nx_work_claim' not in [x['name'] for x in tools]
def call(name,args,token=rw):
    return rpc(token,'tools/call',dict(name=name,arguments=args))
assert 'error' in call('nx_work_claim',{},ro)
service=request('/api/tasks',dict(mode='service',project='ibp',title='توثيق دليل المطور',note='Synthetic fixture',idempotency_key='http-fixture-service'))
assert service['flow']=='documentation' and service['managed']
claim=call('nx_work_claim',dict(pipeline=service['pipeline']))['result']['structuredContent']['task']
assert claim['state']=='running' and claim['executor_name']=='Fixture Executor'
snapshot=claim['instruction_snapshot']
guide_proposal=dict(action='create',expert=claim['expert'],base_hash=snapshot['version']['sha256'],
    base_policy_hash=snapshot['version']['policy_sha256'],english='Synthetic proposed instruction',
    arabic='تعليمات تجريبية مقترحة',reason='Synthetic draft')
request('/api/expert-guides',guide_proposal,403,'https://untrusted.invalid')
guide=request('/api/expert-guides',guide_proposal)
assert guide['status']=='draft' and any(x['id']==guide['id'] for x in request('/api/expert-guides'))
assert 'error' in call('nx_expert_guide_proposals',{},ro)
assert call('nx_expert_guide_proposals',{})['result']['structuredContent']['items']==[]
request('/api/expert-guides',dict(action='accept',id=guide['id'],confirmed=False),409)
assert request('/api/expert-guides',dict(action='accept',id=guide['id'],confirmed=True))['status']=='accepted-for-pr'
assert call('nx_expert_guide_proposals',{})['result']['structuredContent']['items'][0]['id']==guide['id']
assert call('nx_work_claim',dict(pipeline=service['pipeline']))['result']['structuredContent']['task']['instruction_snapshot']==snapshot

args=dict(task=claim['task'],claim_id=claim['claim_id'],seq=claim['seq'])
progress=call('nx_work_progress',dict(args,note='Checked a synthetic fixture'))['result']['structuredContent']
assert progress['state']=='running'
request('/health') # must not block a live claim
assert 'acceptance' in call('nx_work_finish',dict(args,seq=progress['seq'],state='done',evidence='Fixture plan evidence'))['error']['message']
finish=call('nx_work_finish',dict(args,seq=progress['seq'],state='done',evidence='Fixture plan evidence',**acceptance_report(claim)))['result']['structuredContent']
assert finish['state']=='done'
doc=call('nx_work_claim',dict(pipeline=service['pipeline']))['result']['structuredContent']['task']
assert doc['expert']=='documentation-engineer'
result=call('nx_work_finish',dict(task=doc['task'],claim_id=doc['claim_id'],seq=doc['seq'],state='done',evidence='Fixture docs checked',learning=dict(kind='reference',scope='project',title='Fixture reusable source',summary='Synthetic example',source='fixture path @ fixture revision',owner_summary='Fixture summary',why='Fixture rationale',where='Project fixture',acceptance_effect='Fixture check',evidence='Synthetic evidence'),**acceptance_report(doc)))['result']['structuredContent']
assert result['learning_id']
proposal=next(x for x in request('/api/learning') if x['id']==result['learning_id'])
assert proposal['status']=='proposed'
assert request('/api/learning',dict(id=proposal['id'],status='accepted-for-pr'))['status']=='accepted-for-pr'
# Source selection contract through the actual authenticated MCP transport.
schema=next(x for x in rpc(rw,'tools/list',{})['result']['tools'] if x['name']=='nx_work_finish')
assert 'design_review' in schema['inputSchema']['properties'] and 'acceptance' in schema['inputSchema']['properties']
design=request('/api/tasks',dict(mode='service',project='ibp',title='تصميم المكتب الافتراضي',note='Synthetic fixture',idempotency_key='http-fixture-design'))
for _ in range(2):
    packet=call('nx_work_claim',dict(pipeline=design['pipeline']))['result']['structuredContent']
    current=packet['task']
    args=dict(task=current['task'],claim_id=current['claim_id'],seq=current['seq'],state='done',evidence='Fixture only',**acceptance_report(current))
    if current.get('design_policy'):
        assert 'design_review' in call('nx_work_finish',args)['error']['message']
        policy=packet['design_policy']
        source=policy['candidates'][0]['name'] if policy['candidates'] else None
        args['design_review']=dict(selection_reason='Fixture only',project_evidence='Fixture only',
            considered=[dict(source=source,decision='reference',reason='No imports in fixture')] if source else [])
        result=call('nx_work_finish',args)['result']['structuredContent']
        assert result['design_review']['selection_reason']=='Fixture only'
        break
    assert call('nx_work_finish',args)['result']['structuredContent']['state']=='done'
else:
    raise AssertionError('No gated design assignment found')


# Full managed release flow: pre-deploy review never implies live verification.
release=request('/api/tasks',dict(mode='service',project='ibp',title='Release staging',
    note='Synthetic fixture; do not deploy anything',flow='release',idempotency_key='http-fixture-release',
    target_url='https://fixture.invalid/docs',target_environment='staging',deployment_required=True))
while True:
    packet=call('nx_work_claim',dict(pipeline=release['pipeline']))['result']['structuredContent']
    current=packet['task']
    if not current:
        break
    args=dict(task=current['task'],claim_id=current['claim_id'],seq=current['seq'],state='done',
              evidence='Synthetic evidence only',**acceptance_report(current))
    if current['expert']=='documentation-engineer':
        args['learning']=dict(kind='none',summary='Synthetic fixture only')
    done=call('nx_work_finish',args)['result']['structuredContent']
pending=next(x for x in request('/api/tasks') if x.get('pipeline')==release['pipeline']
             and x.get('acceptance_gate',{}).get('status')=='awaiting_deployment_verification')
verification=dict(task=pending['task'],seq=pending['seq'],artifact=dict(environment='staging',
    url='https://fixture.invalid/docs',revision='a'*40,observed=True,evidence='Synthetic attestation only'))
request('/api/acceptance',verification,403,'https://untrusted.invalid')
request('/api/acceptance',dict(verification,artifact=dict(verification['artifact'],revision='b'*40)),409)
verified=request('/api/acceptance',verification)
assert verified['acceptance_gate']['status']=='deployment_verified'
assert verified['acceptance_gate']['verification']=='owner-reported'

old=cookie
request('/logout',{},303)
cookie=old
request('/api/tasks',status=401)
print('Login, access, origin, SSE, persistence, conflicts, plan and logout passed')
