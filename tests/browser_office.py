"""Optional browser acceptance test. Run against an isolated local office DB.
Requires Playwright and Chromium; NX_TEST_CHROMIUM selects an existing binary.
NX_TEST_ORIGIN defaults to http://localhost:8080. Uses synthetic records and
provider-attested fixture reports; never operates on production or real Git repos.
"""
import os
from playwright.sync_api import sync_playwright, expect

ORIGIN = os.getenv('NX_TEST_ORIGIN', 'http://localhost:8080')
GOAL = 'تصميم واجهة لوحة تجريبية مع تحسين تجربة المستخدم'
OFFICE = '.nx-live-office'
STATION = '.nxo-station'
WORK = '.nxo-station.nxo-working'
REVISION = 'a' * 40


def login(page):
    page.goto(ORIGIN+'/login')
    page.locator('input[name=email]').fill(os.environ['NX_EMAIL'])
    page.locator('input[name=password]').fill(os.environ['NX_PASSWORD'])
    page.locator('button.primary').click()
    page.wait_for_selector(OFFICE)
    expect(page.locator('.nxo-notice')).to_have_count(0)


def finish_report(task, seq=None):
    """Synthetic evidence fixture validates the contract, not an actual Git change."""
    brief = task['acceptance_brief']
    report = dict(context_status='matched', repository=brief['target']['repo'],
                  revision=REVISION, surface='/fixture',
                  checks=[dict(id=x['id'], status='pass', evidence='Synthetic fixture: '+x['id'])
                          for x in brief['checks']])
    if brief['target'].get('url'):
        report['target_url'] = brief['target']['url']
    if brief['rendered_artifact_required']:
        report['artifact'] = dict(environment='local', url=ORIGIN+'/fixture', revision=REVISION,
                                  observed=True, evidence='Synthetic acceptance fixture')
    payload = dict(task=task['task'], claim_id=task['claim_id'], seq=seq or task['seq'],
                   state='done', evidence='Synthetic test only', acceptance=report)
    if task.get('design_policy'):
        candidates = task['design_policy']['candidates']
        payload['design_review'] = dict(selection_reason='Fixture only', project_evidence='Fixture',
            considered=[dict(source=candidates[0]['name'], decision='not-applicable', reason='Fixture')]
            if candidates else [])
    if task['expert'] == 'documentation-engineer':
        payload['learning'] = dict(kind='skill', scope='project', title='Synthetic learning candidate',
            summary='Fixture only', source='fixture/core docs/fixture.md @ '+REVISION,
            owner_summary='Synthetic owner-readable summary', why='Reusable in the fixture',
            where='Fixture documentation', acceptance_effect='Test scope only', evidence='Synthetic review fixture')
    return payload


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv('NX_TEST_CHROMIUM') or None,
                                         headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx = browser.new_context(viewport={'width':1440,'height':1000},device_scale_factor=1)
    page = ctx.new_page()
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    login(page)
    def post(path, data, headers=None):
        response = ctx.request.post(ORIGIN+path,data=data,headers=headers or {'Origin':ORIGIN,'X-NX':'console'})
        assert response.ok,(path,response.status)
        return response.json()
    post('/api/projects',dict(id='fixture-core', profile='generic', repo='fixture/core'))
    token = post('/api/mcp-providers',dict(name='Browser fixture executor',scopes='write'))['created']['token']
    def mcp(name,args):
        item = post('/mcp',dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name=name,arguments=args)),
                    {'Authorization':'Bearer '+token,'Content-Type':'application/json'})
        assert 'error' not in item,item
        return item['result']['structuredContent']
    page.reload()
    page.wait_for_selector(OFFICE)
    expect(page.locator(STATION)).to_have_count(21)
    expect(page.locator(WORK)).to_have_count(0)
    expect(page.locator('.floor-live-strip')).to_contain_text('لا عمل مستلم الآن')
    page.locator('details.quick-request > summary').click()
    page.locator('.request-composer select[name=project]').select_option('fixture-core')
    page.locator('.owner-goal textarea').fill(GOAL)
    # No explicit title and no manually assigned expert or flow.
    page.locator('.request-composer button[type=submit]').click()
    expect(page.locator('.workflow-card .request-title')).to_have_text(GOAL)
    expect(page.locator('.dispatch-notice')).to_contain_text('بانتظار بدء التنفيذ')
    expect(page.locator(WORK)).to_have_count(0)
    expect(page.locator('details.quick-request')).not_to_have_attribute('open','')
    idle = page.locator(STATION+'.nxo-idle').first
    idle.click()
    expect(page.locator('.expert-page')).to_be_visible()
    expect(page.locator('.back-btn')).to_be_visible()
    # D67: computed contrast of hero buttons + command band, no white-on-white
    _bad = page.evaluate("""() => { const lum=c=>{const v=c.match(/\\d+/g).slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]}; const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)}; const bad=[]; document.querySelectorAll('.expert-hero button,.command-band button,.command-band b,main.page>header .primary').forEach(el=>{const s=getComputedStyle(el);let bg=s.backgroundColor; let node=el; while(node&&((bg.startsWith('rgba')&&parseFloat(bg.split(',')[3])<0.9)||bg==='transparent')){if(getComputedStyle(node).backgroundImage.includes('gradient')){bg='rgb(11, 37, 69)';break} node=node.parentElement; if(node)bg=getComputedStyle(node).backgroundColor} if(!node)bg='rgb(255, 255, 255)';if(ratio(s.color,bg)<3)bad.push(el.className+' '+s.color+' on '+bg)}); return bad }""")
    assert _bad == [], f'contrast failures: {_bad}'
    assert page.locator('.command-band').count()==1
    assert page.locator('[role=dialog] .command-band').count()==0
    guide=page.locator('.expert-guide')
    expect(guide).to_be_visible()
    expect(guide.locator('pre').first).to_contain_text('اقرأ')
    guide.get_by_text('English',exact=True).click()
    expect(guide.locator('pre').first).to_contain_text('name:')
    guide.get_by_role('button',name='اقترح تحديث التعليمات').click()
    editor=guide.locator('.guide-editor')
    english=editor.locator('textarea').nth(0)
    arabic=editor.locator('textarea').nth(1)
    english.fill(english.input_value()+'\nSynthetic review fixture')
    arabic.fill(arabic.input_value()+'\nتجربة معزولة')
    editor.locator('textarea').nth(2).fill('Synthetic instruction proposal')
    editor.get_by_role('button',name='حفظ مسودة').click()
    expect(guide.locator('.guide-review')).to_contain_text('Synthetic instruction proposal')
    expect(guide.get_by_role('button',name='اعتماد لإعداد PR')).to_be_disabled()
    guide.locator('.guide-review input[type=checkbox]').check()
    guide.get_by_role('button',name='اعتماد لإعداد PR').click()
    expect(guide.locator('.guide-item')).to_contain_text('معتمد لإعداد PR')
    assert len(mcp('nx_expert_guide_proposals',{})['items'])==1
    page.locator('.expert-hero').get_by_role('button',name='مراقبة الوكلاء').click()
    expect(page.locator('.workflow-card')).to_be_visible()
    expect(page.locator('.workflow-card')).to_contain_text('اختيار تلقائي')
    # A second tab watches the same journal, but hidden tabs need not animate.
    other = ctx.new_page()
    other.on('pageerror',lambda e:errors.append(str(e)))
    other.goto(ORIGIN+'/#/office')
    other.wait_for_selector(OFFICE)
    task = mcp('nx_work_claim',{'project':'fixture-core'})['task']
    assert task and task['state']=='running' and task['title']==GOAL and task['brief']==GOAL
    page.bring_to_front()
    expect(page.locator(WORK)).to_have_count(1)
    expect(other.locator(WORK)).to_have_count(1)
    args = dict(task=task['task'],claim_id=task['claim_id'],seq=task['seq'])
    updated = mcp('nx_work_progress',dict(args,note='Verified synthetic layout'))
    expect(page.locator(WORK)).to_contain_text('Verified synthetic layout')
    expect(page.locator(WORK)).to_contain_text('Browser fixture executor')
    expect(other.locator(WORK)).to_contain_text('Verified synthetic layout')
    assert page.evaluate("async () => (await document.fonts.load('700 16px Tajawal','اختبار')).every(f=>f.status==='loaded') && [...document.fonts].some(f=>f.family.includes('Tajawal') && f.status==='loaded')")
    page.locator('.floor-expand').click()
    expect(page.locator('.wide-floor')).to_have_count(1)
    if os.getenv('NX_TEST_SCREENSHOT'): page.screenshot(path=os.environ['NX_TEST_SCREENSHOT'],full_page=True)
    page.locator('.floor-expand').click()
    # On actual connection loss, stop confirmed activity without inventing progress.
    ctx.set_offline(True)
    expect(page.locator('.nxo-notice')).to_be_visible(timeout=45000)
    expect(page.locator(OFFICE)).to_have_attribute('data-motion','paused')
    expect(page.locator(WORK)).to_have_count(0)
    ctx.set_offline(False)
    expect(page.locator('.nxo-notice')).to_have_count(0,timeout=45000)
    expect(page.locator(WORK)).to_have_count(1)
    page.set_viewport_size({'width':390,'height':844})
    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
    if os.getenv('NX_TEST_MOBILE_SCREENSHOT'): page.screenshot(path=os.environ['NX_TEST_MOBILE_SCREENSHOT'],full_page=True)
    done = mcp('nx_work_finish',finish_report(task, updated['seq']))
    assert done['state']=='done'
    expect(page.locator(WORK)).to_have_count(0)
    expect(page.locator('.floor-live-strip')).to_contain_text('لا عمل مستلم الآن')
    # Complete the rest of the synthetic pipeline so review and learning are exercised.
    design_seen = bool(task.get('design_policy'))
    head_seen = bool(task.get('request_head'))
    learned = task['expert'] == 'documentation-engineer'
    for _ in range(30):
        task = mcp('nx_work_claim',{'project':'fixture-core'})['task']
        if not task: break
        # request_head is an actual expert task and must be visible too.
        expect(page.locator(WORK)).to_have_count(1)
        expect(page.locator(WORK)).to_contain_text('Browser fixture executor')
        head_seen |= bool(task.get('request_head'))
        done = mcp('nx_work_finish',finish_report(task))
        assert done['state']=='done',done
        expect(page.locator(WORK)).to_have_count(0)
        design_seen |= bool(task.get('design_policy'))
        learned |= task['expert']=='documentation-engineer'
    assert design_seen and learned and head_seen
    page.set_viewport_size({'width':1440,'height':1000})
    status = page.locator('.track-progress span').nth(1)
    expect(status).to_have_text('بانتظار تحقق النشر')
    page.locator('.release-check').click()
    dialog = page.locator('[role=dialog]')
    expect(dialog).to_contain_text('لا يعتبر النشر متحققا')
    dialog.get_by_text('تسجيل تحقق بعد النشر (إفادة المالك)', exact=True).click()
    deployment = dialog.locator('.acceptance-panel form')
    deployment.locator('select[name=environment]').select_option('staging')
    deployment.locator('input[name=url]').fill(ORIGIN+'/fixture')
    deployment.locator('input[name=revision]').fill(REVISION)
    deployment.locator('textarea[name=evidence]').fill('Synthetic owner attestation; no real deployment')
    deployment.locator('input[name=observed]').check()
    deployment.get_by_role('button',name='تسجيل إفادتي (لا ينشر المشروع)').click()
    expect(dialog.locator('.acceptance-panel')).to_contain_text('إفادة المالك')
    expect(status).to_have_text('مكتمل')
    page.keyboard.press('Escape')
    page.locator('.track-stage button').filter(has_text='المدير الإبداعي').click()
    expect(page.locator('.design-evidence')).to_contain_text('Fixture only')
    expect(page.locator('.acceptance-panel')).to_contain_text('إفادة المنفذ')
    page.keyboard.press('Escape')
    page.goto(ORIGIN+'/#/knowledge')
    # D69 Decision Inbox: plain explanation + direct approve on the card;
    # after approval the card leaves the pending queue for decided history.
    entry = page.locator('.decision-card').filter(has_text='Synthetic learning candidate')
    expect(entry).to_have_count(1)
    expect(entry).to_contain_text('Synthetic owner-readable summary')
    expect(entry).to_contain_text('Reusable in the fixture')
    expect(entry).to_contain_text('Fixture documentation')
    expect(entry).to_contain_text('Test scope only')
    expect(entry).to_contain_text('Synthetic review fixture')
    page.get_by_role('button',name='اعتماد لإعداد PR').first.click()
    expect(page.locator('.decision-card').filter(has_text='Synthetic learning candidate')).to_have_count(0)
    history = page.locator('.learning-history')
    history.locator('summary').click()
    expect(history).to_contain_text('معتمد لإعداد PR')
    page.goto(ORIGIN+'/#/projects')
    card=page.locator('article').filter(has_text='fixture/core')
    expect(card).to_have_count(1)
    expect(card).to_contain_text('لا توجد خريطة معرفة بعد')
    card.get_by_role('button',name='فهم المشروع',exact=True).click()
    expect(page.locator('.workflow-card .request-title')).to_have_text('فهم المشروع')
    task=mcp('nx_work_claim',{'project':'fixture-core'})['task']
    assert task['expert']=='technical-lead' and task['flow']=='project-intelligence'
    sections={k:dict(state='unknown',summary='Synthetic unknown',paths=[]) for k in
              ('architecture','business_workflows','data_and_tenancy','interfaces','design_identity',
               'operations','tests_and_quality','local_instructions','reusable_assets','unknowns')}
    sections['architecture']=dict(state='observed',summary='Synthetic architecture map',paths=['README.md'])
    assert mcp('nx_work_finish',dict(finish_report(task),project_context=dict(repository='fixture/core',revision=REVISION,sections=sections)))['state']=='done'
    page.goto(ORIGIN+'/#/projects')
    expect(card).to_contain_text('خريطة معرفة مقدمة من المنفذ')
    card.get_by_text('عرض خريطة معرفة المشروع',exact=True).click()
    expect(card).to_contain_text('Synthetic architecture map')
    assert not errors,errors
    browser.close()
    print('Browser: owner-goal routing, 21 desks, dual-window SSE, offline/reconnect, named claim/progress, font, mobile, acceptance, owner deployment attestation, learning review passed')
