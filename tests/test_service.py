import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import nx_office as app
from nx_service import classify

def design_report(row):
    policy=row.get('design_policy')
    if not policy:
        return {}
    return {'design_review':dict(selection_reason='Fixture reuses existing design',project_evidence='Fixture only',
        considered=[dict(source=policy['candidates'][0]['name'],decision='not-applicable',
                         reason='No external source required in fixture')] if policy['candidates'] else [])}


FIXTURE_REVISION = 'a'*40


def acceptance_report(row):
    brief = row.get('acceptance_brief')
    if not brief:
        return {}
    target = brief['target']
    raw = dict(repository=target['repo'],revision=FIXTURE_REVISION,surface='Synthetic fixture route /docs',
               context_status='matched',checks=[dict(id=x['id'],status='pass',evidence='Synthetic test of '+x['id'])
                                                for x in brief['checks']])
    if target.get('url'):
        raw['target_url']=target['url']
    if brief['rendered_artifact_required']:
        raw['artifact']=dict(environment='local',url='http://localhost:8080/docs',
                             revision=FIXTURE_REVISION,observed=True,evidence='Synthetic browser fixture')
    return {'acceptance':raw}


def learning_report():
    return dict(kind='skill',scope='global',title='Fixture skill',summary='Generic lesson',
                source='org/ibp docs/example.md @ fixture',owner_summary='Synthetic lesson for owner',
                why='Synthetic reuse reason',where='Shared fixture',acceptance_effect='Synthetic outcome',
                evidence='Synthetic review evidence')


class ManagedServiceTests(unittest.TestCase):
    def setUp(self):
        self.legacy=patch.dict(os.environ,{"NX_QUALITY_PROJECTS":""})
        self.legacy.start(); self.addCleanup(self.legacy.stop)
        self.work=tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.db=patch.object(app,'DB',self.work.name+'/db')
        self.db.start()
        self.addCleanup(self.db.stop)
        self.projects=patch.object(app,'PROJECTS',{})
        self.projects.start()
        self.addCleanup(self.projects.stop)
        app.init()
        app.save_project(dict(id='ibp',profile='ibp',repo='org/ibp'))
        self.a=dict(id='a',name='Muse fixture',scopes=['read','write'])
        self.b=dict(id='b',name='Codex fixture',scopes=['read','write'])
        self.request=dict(mode='service',project='ibp',title='اقتـبس تصميم لوحة Admin Hub',note='تطوير واجهة وتجربة المستخدم',idempotency_key='fixture-request-1')

    def test_reference_scope_and_instruction_snapshot(self):
        app.save_project(dict(id='reference',profile='generic',repo='org/reference'))
        data=dict(self.request,source_project='reference',asset_type='design',asset_locator='Settings')
        row=app.write(data)
        target=row['acceptance_brief']['target']
        self.assertEqual(target['repo'],'org/ibp')
        self.assertEqual(target['reuse_source']['repo'],'org/reference')
        self.assertEqual(target['reuse_source']['access'],'read-only')
        self.assertIn('asset-origin',{c['id'] for c in row['acceptance_brief']['checks']})
        with self.assertRaises(ValueError):
            app.write(dict(data,asset_locator='Different surface'))
        with self.assertRaises(ValueError):
            app.write(dict(data,idempotency_key='fixture-self-copy',source_project='ibp'))
        packet=app.claim_work(self.a,{'project':'ibp'})
        task=packet['task']
        self.assertIn('NX shared operating policy',packet['instructions'])
        self.assertEqual(task['instruction_snapshot']['version'],packet['instruction_version'])
        raw=acceptance_report(task)['acceptance']
        with self.assertRaises(ValueError):
            app.acceptance.validate_report(task['acceptance_brief'],raw,'done')
        raw['reuse_evidence']=dict(repository='org/wrong',revision='b'*40,source_paths='src/origin',receiving_paths='src/target')
        with self.assertRaises(ValueError):
            app.acceptance.validate_report(task['acceptance_brief'],raw,'done')
        raw['reuse_evidence']['repository']='org/reference'
        report,_=app.acceptance.validate_report(task['acceptance_brief'],raw,'done')
        self.assertEqual(report['reuse_evidence']['revision'],'b'*40)

    def test_project_intelligence_read_only_context_and_reuse(self):
        request=dict(self.request,title='فهم المشروع',note='Read-only repository inspection',flow='project-intelligence')
        with self.assertRaises(ValueError):
            app.write(dict(request,deployment_required=True))
        row=app.write(request)
        self.assertEqual(row['experts'],['technical-lead'])
        packet=app.claim_work(self.a,{'pipeline':row['pipeline']})
        task=packet['task']
        self.assertIn('Read-only project intelligence',packet['instruction'])
        self.assertIsNone(packet['previous_project_context'])
        finish=dict(task=task['task'],claim_id=task['claim_id'],seq=task['seq'],evidence='Synthetic inspection',state='done',**acceptance_report(task))
        with self.assertRaises(ValueError):
            app.update_work(self.a,finish,finish=True)
        report=dict(repository='org/ibp',revision=FIXTURE_REVISION,sections={
            k:dict(state='unknown',summary='Synthetic unknown',paths=[]) for k in app.context.SECTIONS})
        report['sections']['architecture']=dict(state='observed',summary='Fixture architecture',paths=[])
        with self.assertRaises(ValueError):
            app.update_work(self.a,dict(finish,project_context=report),finish=True)
        report['sections']['architecture']['paths']=['README.md']
        with self.assertRaises(ValueError):
            app.update_work(self.a,dict(finish,project_context=dict(report,repository='org/wrong')),finish=True)
        with self.assertRaises(ValueError):
            app.update_work(self.a,dict(finish,project_context=dict(report,revision='b'*40)),finish=True)
        completed=app.update_work(self.a,dict(finish,project_context=report),finish=True)
        self.assertEqual(completed['project_context_revision'],FIXTURE_REVISION)
        row=app.write(dict(self.request,idempotency_key='fixture-followup'))
        packet=app.claim_work(self.a,{'pipeline':row['pipeline']})
        self.assertEqual(packet['previous_project_context']['revision'],FIXTURE_REVISION)
        self.assertEqual(packet['previous_project_context']['verification'],'provider-reported')
        with app.connect() as db:
            self.assertIsNone(app.context.get(db,'ibp','org/remapped'))

    def test_classification(self):
        for title,flow in [('تصميم لوحة التحكم','enterprise'),('مراجعة قاعدة البيانات','database'),
                           ('ربط MCP','mcp'),('اختبار الأمن السيبراني','security'),('رفع staging','release'),
                           ('ربط هيئة التأمين','government-integration'),('create a landing page','landing'),
                           ('توثيق API','documentation'),('اكتب لنا شيئا','triage')]:
            self.assertEqual(classify(title)['flow'],flow,title)

    def test_idempotency_profile_scope_and_stage_order(self):
        r=app.write(self.request)
        self.assertEqual(r['flow'],'enterprise')
        self.assertEqual(r['pipeline'],app.write(self.request)['pipeline'])
        self.assertIn('nx-engineering-learning',r['skills'])
        self.assertIn('nx-ibp-document-review',r['skills'])
        self.assertRaises(ValueError,app.write,dict(self.request,project='unknown'))
        self.assertRaises(ValueError,app.write,dict(self.request,title='مهمة أخرى'))
        self.assertRaises(ValueError,app.write,dict(self.request,flow='database'))
        rows=app.latest_rows(app.connect())
        self.assertTrue(all(v['state']=='waiting' for v in rows if v['stage']>0))
        self.assertTrue(all(v['state']=='open' for v in rows if v['stage']==0))

    def test_lease_and_automatic_handoffs(self):
        r=app.write(self.request)
        p=app.claim_work(self.a,{'pipeline':r['pipeline']})
        t=p['task']
        self.assertEqual(t['state'],'running')
        self.assertEqual(t['executor_name'],self.a['name'])
        self.assertTrue(p['skill_paths'])
        self.assertEqual(app.claim_work(self.a,{})['task']['claim_id'],t['claim_id'])
        self.assertIsNone(app.claim_work(self.b,{})['task'])
        args=dict(task=t['task'],claim_id=t['claim_id'],seq=t['seq'],note='Reviewed fixture project context')
        self.assertRaises(ValueError,app.update_work,self.b,args)
        self.assertRaises(ValueError,app.write,dict(task=t['task'],seq=t['seq'],state='done',note='bypass'))
        progress=app.update_work(self.a,args)
        self.assertEqual(app.health()['ok'],True)
        self.assertEqual(app.claim_work(self.a,{})['task']['state'],'running')
        self.assertRaises(ValueError,app.update_work,self.a,args)
        finish=dict(task=t['task'],claim_id=t['claim_id'],seq=progress['seq'],evidence='Fixture test: no source edits',state='done',**design_report(t),**acceptance_report(t))
        self.assertEqual(app.update_work(self.a,finish,True)['state'],'done')
        self.assertEqual(app.update_work(self.a,finish,True)['state'],'done')
        self.assertRaises(ValueError,app.update_work,self.a,dict(finish,evidence='conflicting evidence'),True)
        next_=app.claim_work(self.b,{})['task']
        self.assertEqual(next_['stage'],0)
        app.update_work(self.b,dict(task=next_['task'],claim_id=next_['claim_id'],seq=next_['seq'],evidence='Fixture review complete',state='done',**design_report(next_),**acceptance_report(next_)),True)
        nxt=app.claim_work(self.a,{})
        self.assertEqual(nxt['task']['stage'],1)
        self.assertEqual(len(nxt['previous_results']),2)
        self.assertTrue(nxt['task']['state']=='running')

    def test_learning_proposal_and_owner_acceptance(self):
        r=app.write(dict(self.request,title='توثيق دليل المطور',note='',idempotency_key='fixture-doc'))
        first=app.claim_work(self.a,{})['task']
        app.update_work(self.a,dict(task=first['task'],claim_id=first['claim_id'],seq=first['seq'],state='done',evidence='Fixture plan',**acceptance_report(first)),True)
        doc=app.claim_work(self.b,{})['task']
        self.assertEqual(doc['expert'],'documentation-engineer')
        args=dict(task=doc['task'],claim_id=doc['claim_id'],seq=doc['seq'],state='done',evidence='Fixture documentation',**acceptance_report(doc))
        self.assertRaises(ValueError,app.update_work,self.b,args,True)
        result=app.update_work(self.b,dict(args,learning=learning_report()),True)
        with app.connect() as db: items=app.learning_items(db)
        self.assertEqual(len(items),1)
        self.assertEqual(items[0]['status'],'proposed')
        self.assertEqual(result['learning_id'],items[0]['id'])
        self.assertEqual(app.review_learning(dict(id=items[0]['id'],status='accepted-for-pr'))['status'],'accepted-for-pr')
        self.assertRaises(ValueError,app.review_learning,dict(id=items[0]['id'],status='dismissed'))

    def test_expiry_and_read_scope(self):
        app.write(self.request)
        self.assertRaises(ValueError,app.claim_work,dict(id='read',scopes=['read']),{})
        p=app.claim_work(self.a,{})['task']
        with patch.object(app.time,'time',return_value=p['claim_until']/1000+1):
            self.assertIsNone(app.claim_work(self.b,{})['task'])
            self.assertRaises(ValueError,app.update_work,self.a,dict(task=p['task'],claim_id=p['claim_id'],seq=p['seq'],note='late'))
        rows=app.latest_rows(app.connect())
        self.assertEqual(next(r for r in rows if r['task']==p['task'])['state'],'blocked')

    def test_repo_alias_and_relink(self):
        app.write(self.request)
        one=app.claim_work(self.a,{})['task']
        app.save_project(dict(id='alias',profile='generic',repo='ORG/IBP'))
        app.write(dict(self.request,project='alias',idempotency_key='fixture-alias'))
        self.assertIsNone(app.claim_work(self.b,{'project':'alias'})['task'])
        app.save_project(dict(id='ibp',profile='ibp',repo='org/new'))
        self.assertRaises(ValueError,app.update_work,self.a,dict(task=one['task'],claim_id=one['claim_id'],seq=one['seq'],note='stale repo'))
        self.assertIsNone(app.claim_work(self.b,{'project':'ibp'})['task'])
        with app.connect() as db:
            self.assertEqual(next(x for x in app.latest_rows(db) if x['task']==one['task'])['state'],'blocked')

    def test_revoke_named_executor(self):
        app.write(self.request)
        created=app.save_mcp_provider(dict(name='Fixture',scopes='write'))['created']
        actor=app.mcp_identity('Bearer '+created['token'])
        row=app.claim_work(actor,{})['task']
        result=app.save_mcp_provider(dict(action='remove',id=actor['id']))
        self.assertNotIn(actor['id'],[x['id'] for x in result['providers']])
        self.assertIsNone(app.mcp_identity('Bearer '+created['token']))
        self.assertRaises(ValueError,app.claim_work,actor,{})
        with app.connect() as db:
            self.assertEqual(next(x for x in app.latest_rows(db) if x['task']==row['task'])['state'],'blocked')

    def test_ambiguous_classification(self):
        self.assertEqual(classify('integrate two services')['flow'],'engineering')
        self.assertEqual(classify('لا تنشر التغيير، أصلح خلل الواجهة')['flow'],'triage')

    def test_design_evidence_gate_and_handoff(self):
        r=app.write(dict(self.request,title='تصميم المكتب الافتراضي',note='',idempotency_key='fixture-office'))
        # Stage zero has product and creative director. Every gated row requires report.
        reports=0
        while True:
            packet=app.claim_work(self.a,{'pipeline':r['pipeline']})
            task=packet.get('task')
            if task is None:
                break
            args=dict(task=task['task'],claim_id=task['claim_id'],seq=task['seq'],state='done',evidence='Synthetic fixture only',**acceptance_report(task))
            if task.get('design_policy'):
                self.assertTrue(packet['design_policy']['required'])
                self.assertRaisesRegex(ValueError,'design_review',app.update_work,self.a,args,True)
                invalid=dict(selection_reason='Fixture',project_evidence='Fixture',considered=[dict(source='not in registry',decision='reference',reason='No')])
                self.assertRaisesRegex(ValueError,'design_review',app.update_work,self.a,dict(args,design_review=invalid),True)
                args.update(design_report(task))
                reports+=1
            if task['expert']=='documentation-engineer':
                args['learning']={'kind':'none','summary':'Fixture only'}
                self.assertTrue(any(x.get('design_review') for x in packet['previous_results']))
            done=app.update_work(self.a,args,True)
            if task.get('design_policy'):
                self.assertIn('design_review',done)
        self.assertGreater(reports,5)
        with app.connect() as db:
            self.assertTrue(all(x['state']=='done' for x in app.latest_rows(db)))

    def test_design_frontend_motion_routing_trio(self):
        # Owner D70: Enterprise UX NX/16, Senior Frontend NX/06, Motion NX/19
        # must be assigned explicitly on design/frontend/motion tasks, even
        # when another flow (release/deploy) is primary.
        import sys, json
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        from nx_service import classify, combine_stages
        flows = json.loads((Path(__file__).resolve().parents[1] / 'registry/workflows.json').read_text())
        for title, brief in [
            ('إعادة بناء الواجهة بمكونات AffectUI', 'design dashboard deploy frontend motion'),
            ('تصميم لوحة', 'dashboard design'),
            ('مراقبة الخبراء', 'virtual office motion'),
        ]:
            r = classify(title, brief)
            stages = combine_stages(r['flow'], r['matches'], flows)
            assigned = {e for s in stages for e in s}
            for expert in ('enterprise-ux', 'frontend-engineer', 'motion-designer'):
                self.assertIn(expert, assigned, (title, stages))
        for flow in ('enterprise', 'office', 'landing', 'mobile'):
            assigned = {e for s in flows[flow] for e in s}
            for expert in ('enterprise-ux', 'frontend-engineer', 'motion-designer'):
                self.assertIn(expert, assigned, flow)

if __name__=='__main__':
    unittest.main()

class D72RoutingCompleteness(unittest.TestCase):
    def test_no_silent_omission_any_signal(self):
        import sys, json
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        from nx_service import classify, combine_stages, required_experts
        flows = json.loads((Path(__file__).resolve().parents[1] / 'registry/workflows.json').read_text())
        cases = [
            ('deploy dashboard motion', {'enterprise-ux','frontend-engineer','motion-designer','ui-ux-designer','design-system-engineer','devops-engineer'}),
            ('إصلاح خلل في الواجهة والحركة', {'frontend-engineer','enterprise-ux','motion-designer'}),
            ('security database mcp', {'cybersecurity-engineer','database-engineer','mcp-architect'}),
            ('mobile landing design', {'mobile-ux','landing-designer','enterprise-ux','motion-designer'}),
        ]
        for text, expected in cases:
            r = classify(text, text)
            stages = combine_stages(r['flow'], r['matches'], flows, text)
            assigned = {e for s in stages for e in s}
            self.assertTrue(expected <= assigned, (text, expected - assigned, stages))
            self.assertTrue(set(required_experts(r['flow'], r['matches'], text)) <= assigned)
