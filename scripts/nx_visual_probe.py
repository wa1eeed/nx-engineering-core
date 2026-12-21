"""Private independent browser collector. Requires Playwright and Chromium.
Use only owner-approved preview/staging origins, with separate revision endpoints.
Screenshots remain on the verifier host; signed receipt sends hashes + metrics.
"""
import argparse
import hashlib
import hmac
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

# Conservative contrast evaluator for solid backgrounds; unsupported complex
# surfaces are unknown and cannot pass the receipt. This is not full WCAG audit.
MEASURE=r'''() => {
  const rgb = s => { const m=s.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)$/);return m?[+m[1],+m[2],+m[3],m[4]===undefined?1:+m[4]]:null };
  const lum = c => c.slice(0,3).map(x=>x/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
  let unreadable=0,unknown=0,checked=0;
  for(const el of document.querySelectorAll('body *')){
    if(!el.getClientRects().length||!Array.from(el.childNodes).some(n=>n.nodeType===3&&n.textContent.trim()))continue;
    let cs=getComputedStyle(el);
    if(cs.visibility!=='visible'||cs.display==='none')continue;
    let rect=el.getBoundingClientRect(); if(rect.width===0||rect.height===0)continue;
    let fg=rgb(cs.color),bg=null,complex=false;
    for(let p=el;p;p=p.parentElement){let a=getComputedStyle(p),b=rgb(a.backgroundColor);
       if(a.backgroundImage!=='none'||+a.opacity<1){complex=true;break}
       if(b&&b[3]===1){bg=b;break}if(b&&b[3]>0){complex=true;break}}
    checked++;
    if(complex||!fg||fg[3]!==1){unknown++;continue}
    bg=bg||[255,255,255,1];let l1=lum(fg),l2=lum(bg);
    let large=parseFloat(cs.fontSize)>=24||(parseFloat(cs.fontSize)>=18.66&&parseInt(cs.fontWeight)>=700);
    if((Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05)<(large?3:4.5))unreadable++;
  }
  return {overflow:document.documentElement.scrollWidth>innerWidth+1,unreadable,unknown_contrast:unknown,checked};
}'''


def origin(value):
    u=urlsplit(value)
    if u.scheme not in ('http','https') or not u.hostname or u.username or u.password or u.path not in ('','/') or u.query or u.fragment:
        raise ValueError('Use authorized origin only')
    return value.rstrip('/')


def verify_revision(page,base,revision):
    response=page.request.get(base+'/health',timeout=15000,max_redirects=0)
    if not response.ok or response.json().get('revision')!=revision:
        raise ValueError('Preview health must expose the exact tested Git SHA')


def capture(browser,base,revision,route,width,dest):
    ctx=browser.new_context(viewport=dict(width=width,height=1000 if width==1440 else 844),reduced_motion='reduce')
    page=ctx.new_page(); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    try:
        verify_revision(page,base,revision)
        response=page.goto(base+route,wait_until='networkidle',timeout=45000)
        if not response or not response.ok or (urlsplit(page.url).path,urlsplit(page.url).fragment)!=(urlsplit(base+route).path,urlsplit(base+route).fragment) or urlsplit(page.url).netloc!=urlsplit(base).netloc:
            raise ValueError('Actual route not reached (including login redirects)')
        page.locator('body').wait_for()
        metrics=page.evaluate(MEASURE)
        if not metrics['checked']:
            raise ValueError('No measurable visible text')
        page.screenshot(path=str(dest),full_page=True,animations='disabled')
        verify_revision(page,base,revision)
        return dict(metrics,page_errors=len(errors),sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    finally:
        ctx.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',type=Path,required=True)
    p.add_argument('--artifacts',type=Path,required=True)
    p.add_argument('--office',required=True)
    args=p.parse_args()
    cfg=json.loads(args.manifest.read_text())
    baseline=origin(cfg['baseline_origin']);candidate=origin(cfg['candidate_origin'])
    assert baseline!=candidate
    for key in ('base_revision','revision'):
        if not re.fullmatch(r'[a-f0-9]{40}',cfg[key]): raise ValueError('Full Git SHA required')
    routes=cfg['routes']
    if not routes or len(routes)>50 or any(not isinstance(r,str) or not r.startswith('/') or r.startswith('//') or '\\' in r or '?' in r for r in routes):
        raise ValueError('Explicit safe routes required')
    os.umask(0o077)
    args.artifacts.mkdir(mode=0o700,parents=True,exist_ok=False)
    from playwright.sync_api import sync_playwright
    surfaces=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('NX_TEST_CHROMIUM') or None)
        for idx,route in enumerate(routes):
            sizes=[]
            for width in (390,1440):
                before=capture(browser,baseline,cfg['base_revision'],route,width,args.artifacts/f'{idx}-{width}-before.png')
                after=capture(browser,candidate,cfg['revision'],route,width,args.artifacts/f'{idx}-{width}-after.png')
                sizes.append(dict(width=width,before_sha256=before['sha256'],after_sha256=after['sha256'],**{k:v for k,v in after.items() if k!='sha256'}))
            surfaces.append(dict(route=route,viewports=sizes))
        browser.close()
    packet=dict(pipeline=cfg['pipeline'],repository=cfg['repository'],base_revision=cfg['base_revision'],revision=cfg['revision'],surfaces=surfaces)
    raw=json.dumps(packet).encode()
    (args.artifacts/'receipt.json').write_bytes(raw)
    secret=os.environ['NX_QUALITY_COLLECTOR_SECRET']
    if len(secret)<32: raise ValueError('Collector secret too short')
    office=origin(args.office)
    if urlsplit(office).scheme!='https' and urlsplit(office).hostname not in ('localhost','127.0.0.1'):
        raise ValueError('HTTPS office required')
    from nx_mcp_runner import NoRedirect
    from urllib.request import build_opener
    req=Request(office+'/webhooks/quality-visual',data=raw,headers={'Content-Type':'application/json','X-NX-Quality-Signature':'sha256='+hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest()})
    with build_opener(NoRedirect()).open(req,timeout=30) as r:
        print(r.read().decode())


if __name__=='__main__':
    main()
