"""Optional browser acceptance test. Run against an isolated local office DB.
Requires Playwright and Chromium; use NX_TEST_CHROMIUM for an existing binary.
Uses synthetic repository names and no external operations.
"""
import os
from playwright.sync_api import sync_playwright

ORIGIN='http://localhost:8080'


def login(page):
    page.goto(ORIGIN+'/login')
    page.locator('input[name=email]').fill(os.environ['NX_EMAIL'])
    page.locator('input[name=password]').fill(os.environ['NX_PASSWORD'])
    page.locator('button.primary').click()
    page.wait_for_selector('.office-floor')


with sync_playwright() as playwright:
    browser=playwright.chromium.launch(executable_path=os.getenv('NX_TEST_CHROMIUM') or None,
                                       headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=browser.new_context(viewport={'width':1440,'height':1000},device_scale_factor=1)
    page=ctx.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    login(page)
    def post(path,data,headers=None):
        response=ctx.request.post(ORIGIN+path,data=data,headers=headers or {'Origin':ORIGIN,'X-NX':'console'})
        assert response.ok,(path,response.status)
        return response.json()
    post('/api/projects',dict(id='fixture-core',profile='generic',repo='fixture/core'))
    token=post('/api/mcp-providers',dict(name='Browser fixture executor',scopes='write'))['created']['token']
    def mcp(name,args):
        item=post('/mcp',dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name=name,arguments=args)),
                  {'Authorization':'Bearer '+token,'Content-Type':'application/json'})
        assert 'error' not in item,item
        return item['result']['structuredContent']
    page.reload()
    page.wait_for_selector('.office-floor')
    page.locator('details.quick-request summary').click()
    page.locator('.request-composer select').select_option('fixture-core')
    page.locator('.request-composer input[name=title]').fill('تصميم واجهة لوحة تجريبية')
    page.locator('.request-composer textarea').fill('Browser fixture only')
    page.locator('.request-composer button[type=submit]').click()
    page.locator('.workflow-card .request-title').get_by_text('تصميم واجهة لوحة تجريبية').wait_for()
    assert page.locator('.office-seat').count()==21
    assert page.locator('details.quick-request').get_attribute('open') is None
    idle=page.locator('.office-seat.idle').first
    idle.click()
    assert page.locator('[role=dialog]').count()==1
    assert page.evaluate("document.querySelector('[role=dialog]').contains(document.activeElement)")
    page.keyboard.press('Escape')
    assert page.locator('[role=dialog]').count()==0
    assert 'تصميم الأنظمة' in page.locator('.workflow-card').inner_text()
    # A second tab watches the same journal.
    other=ctx.new_page()
    other.goto(ORIGIN+'/#/office')
    other.wait_for_selector('.office-floor')
    task=mcp('nx_work_claim',{'project':'fixture-core'})['task']
    assert task and task['state']=='running'
    page.locator('.office-seat.working').wait_for()
    other.locator('.office-seat.working').wait_for()
    args=dict(task=task['task'],claim_id=task['claim_id'],seq=task['seq'])
    updated=mcp('nx_work_progress',dict(args,note='Verified synthetic layout'))
    page.locator('.office-seat.working').get_by_text('Verified synthetic layout').wait_for()
    assert 'Browser fixture executor' in page.locator('.office-seat.working').inner_text()
    # Test actual font load, not just CSS family declaration.
    assert page.evaluate("async () => (await document.fonts.load('700 16px Tajawal','اختبار')).every(f=>f.status==='loaded') && [...document.fonts].some(f=>f.family.includes('Tajawal') && f.status==='loaded')")
    page.locator('.floor-expand').click()
    assert page.locator('.wide-floor').count()==1
    page.locator('.floor-expand').click()
    if os.getenv('NX_TEST_SCREENSHOT'): page.screenshot(path=os.environ['NX_TEST_SCREENSHOT'],full_page=True)
    page.set_viewport_size({'width':390,'height':844})
    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
    assert not errors,errors
    finish=dict(args,seq=updated['seq'],state='done',evidence='Synthetic test only')
    if task.get('design_policy'):
        candidates=task['design_policy']['candidates']
        finish['design_review']=dict(selection_reason='Fixture only',project_evidence='Fixture',considered=[dict(source=candidates[0]['name'],decision='not-applicable',reason='Fixture')] if candidates else [])
    done=mcp('nx_work_finish',finish)
    assert done['state']=='done'
    page.locator('.office-seat.working').wait_for(state='detached')
    # If product management was claimed first, complete the design peer as well.
    if not task.get('design_policy'):
        task=mcp('nx_work_claim',{'project':'fixture-core'})['task']
        assert task.get('design_policy')
        candidates=task['design_policy']['candidates']
        mcp('nx_work_finish',dict(task=task['task'],claim_id=task['claim_id'],seq=task['seq'],state='done',evidence='Synthetic test only',
            design_review=dict(selection_reason='Fixture only',project_evidence='Fixture',
            considered=[dict(source=candidates[0]['name'],decision='not-applicable',reason='Fixture')] if candidates else [])))
    page.set_viewport_size({'width':1440,'height':1000})
    page.locator('.track-stage button').filter(has_text='المدير الإبداعي').click()
    page.locator('.design-evidence').get_by_text('Fixture only',exact=True).wait_for()
    assert not errors,errors
    browser.close()
    print('Browser: routing, 21 desks, dual-window SSE, progress, executor identity, local font, expansion, mobile and completion passed')
