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
old=cookie
request('/logout',{},303)
cookie=old
request('/api/tasks',status=401)
print('Login, access, origin, SSE, persistence, conflicts, plan and logout passed')
