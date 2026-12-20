"""Synthetic acceptance contracts and real journal enforcement (no product/deploy)."""
import copy
import json
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))

import nx_engineering_evidence as gate
from nx_service import classify
import test_service as baseline
from test_service import acceptance_report, design_report, learning_report, FIXTURE_REVISION
import nx_office as app


class ContractTests(unittest.TestCase):
    def brief(self, flow='enterprise', role='frontend-engineer', options=None):
        routing=classify('design dashboard') if flow=='enterprise' else classify('database schema migration') if flow=='database' else classify('deploy staging')
        target=gate.request_target(options or {},flow,'design dashboard' if flow=='enterprise' else 'deploy staging','')
        row=dict(expert=role,flow=flow,project='fixture',repo='org/fixture',profile='generic')
        return gate.build_brief(row,routing,target)

    def test_task_specific_checks(self):
        design=self.brief()
        self.assertTrue(design['rendered_artifact_required'])
        self.assertTrue({'functional-verification','non-regression','rendered-ui','design-conformance','resource-selection'} <= {item['id'] for item in design['checks']})
        backend=self.brief('database','backend-engineer')
        self.assertFalse(backend['rendered_artifact_required'])
        self.assertNotIn('design-conformance',[item['id'] for item in backend['checks']])
        plan=self.brief('enterprise','product-manager')
        self.assertIn('acceptance-scenarios',[item['id'] for item in plan['checks']])
        self.assertFalse(plan['rendered_artifact_required'])

    def test_rendered_artifact_and_exact_context(self):
        brief=self.brief(options=dict(target_url='https://fixture.invalid/docs',target_environment='production'))
        raw=acceptance_report(dict(acceptance_brief=brief))['acceptance']
        result,status=gate.validate_report(brief,raw,'done')
        self.assertEqual(status['status'],'passed_pre_deploy')
        self.assertEqual(status['verification'],'provider-reported')
        self.assertEqual(result['artifact']['environment'],'local')
        for variant in (
            dict(raw,repository='other/repo'),
            dict(raw,context_status='mismatch'),
            dict(raw,target_url='https://fixture.invalid/wrong'),
            dict(raw,artifact=None),
            dict(raw,revision='abc1234'),
            dict(raw,artifact=dict(raw['artifact'],observed=False)),
            dict(raw,artifact=dict(raw['artifact'],revision='b'*40)),
            dict(raw,artifact=dict(raw['artifact'],url='http://localhost:8080/wrong')),
            dict(raw,artifact=dict(raw['artifact'],environment='production',url='https://elsewhere.invalid/docs')),
        ):
            with self.subTest(variant=variant):
                self.assertRaisesRegex(ValueError,'acceptance:',gate.validate_report,brief,variant,'done')
        blocked, status=gate.validate_report(brief,dict(context_status='unclear',clarification='Which dashboard is intended?'),'blocked')
        self.assertEqual(status['status'],'blocked')
        self.assertIn('Which dashboard',blocked['clarification'])

    def test_fail_missing_and_not_applicable_cannot_pass(self):
        brief=self.brief()
        raw=acceptance_report(dict(acceptance_brief=brief))['acceptance']
        self.assertRaisesRegex(ValueError,'structured acceptance',gate.validate_report,brief,None,'done')
        for checks in (raw['checks'][:-1], [], raw['checks']+[raw['checks'][0]]):
            self.assertRaisesRegex(ValueError,'acceptance:',gate.validate_report,brief,dict(raw,checks=checks),'done')
        for status in ('fail','not-applicable'):
            bad=copy.deepcopy(raw)
            next(c for c in bad['checks'] if c['id']=='non-regression')['status']=status
            self.assertRaisesRegex(ValueError,'acceptance:',gate.validate_report,brief,bad,'done')

    def test_release_inference_not_authorization(self):
        self.assertTrue(gate.request_target({},'release','deploy staging','')['deployment_required'])
        self.assertFalse(gate.request_target({},'release','review release plan','')['deployment_required'])
        self.assertTrue(gate.request_target({},'enterprise','Redesign dashboard','')['deployment_required'])
        self.assertTrue(gate.request_target(dict(target_environment='staging'),'enterprise','تطوير تصميم لوحة','')['deployment_required'])
        self.assertFalse(gate.request_target({},'enterprise','Review dashboard design','')['deployment_required'])
        self.assertFalse(gate.request_target(dict(target_environment='local'),'enterprise','Implement dashboard','')['deployment_required'])
        self.assertFalse(gate.request_target(dict(deployment_required=False),'release','deploy staging','')['deployment_required'])
        self.assertRaisesRegex(ValueError,'staging or production',gate.request_target,
                               dict(deployment_required=True,target_environment='local'),'release','deploy','')
        self.assertRaisesRegex(ValueError,'credentials',gate.request_target,
                               dict(target_url='https://name:secret@fixture.invalid'),'engineering','x','')


class JournalAcceptanceTests(unittest.TestCase):
    """Reuse the isolated app fixture, not product repositories."""
    setUp = baseline.ManagedServiceTests.setUp

    def submit(self,task, report=None, **overrides):
        args=dict(task=task['task'],claim_id=task['claim_id'],seq=task['seq'],state='done',
                  evidence='Synthetic test only',**(report if report is not None else acceptance_report(task)),**design_report(task))
        if task['expert']=='documentation-engineer':
            args['learning']=dict(kind='none',summary='Synthetic review only')
        args.update(overrides)
        return app.update_work(self.a,args,True)

    def complete(self,request):
        service=app.write(request)
        while True:
            packet=app.claim_work(self.a,{'pipeline':service['pipeline']})
            if not packet.get('task'):
                break
            self.submit(packet['task'])
        with app.connect() as db:
            return [row for row in app.latest_rows(db) if row.get('pipeline')==service['pipeline']]

    def test_mismatch_is_blocked_and_does_not_advance(self):
        service=app.write(dict(self.request,surface_hint='Admin Hub',target_url='https://fixture.invalid/docs'))
        row=app.claim_work(self.a,{'pipeline':service['pipeline']})['task']
        with self.assertRaisesRegex(ValueError,'structured acceptance'):
            self.submit(row,{})
        with self.assertRaisesRegex(ValueError,'repository differs'):
            raw=acceptance_report(row)
            raw['acceptance']['repository']='org/wrong'
            self.submit(row,raw)
        out=self.submit(row,{'acceptance':dict(context_status='mismatch',clarification='Please confirm dashboard and route',repository='org/wrong')},state='blocked')
        self.assertEqual(out['acceptance_gate']['status'],'blocked')
        self.assertEqual(out['acceptance']['clarification'],'Please confirm dashboard and route')
        with app.connect() as db:
            self.assertTrue(all(x['state']=='waiting' for x in app.latest_rows(db) if x['stage']>0))
        self.assertIsNone(app.claim_work(self.b,{})['task'])

    def test_progress_discovery_requires_clarification_and_blocks_immediately(self):
        service=app.write(self.request)
        row=app.claim_work(self.a,{'pipeline':service['pipeline']})['task']
        args=dict(task=row['task'],claim_id=row['claim_id'],seq=row['seq'],note='Target uncertain',context_status='unclear')
        self.assertRaisesRegex(ValueError,'clarification',app.update_work,self.a,args)
        blocked=app.update_work(self.a,dict(args,clarification='Which account dashboard should be changed?'))
        self.assertEqual(blocked['state'],'blocked')
        self.assertEqual(blocked['acceptance_gate']['status'],'blocked')
        self.assertIsNone(app.claim_work(self.b,{'pipeline':service['pipeline']})['task'])

    def test_design_delivery_pending_for_deployed_target(self):
        rows=self.complete(dict(self.request,target_environment='production',target_url='https://fixture.invalid/docs'))
        self.assertTrue(any(x['acceptance_gate']['status']=='awaiting_deployment_verification' for x in rows))
        self.assertTrue(any(x.get('acceptance',{}).get('artifact',{}).get('environment')=='local' for x in rows))
        self.assertFalse(any(x['acceptance_gate']['status']=='deployment_verified' for x in rows))

    def test_predeploy_completion_is_not_live_verification(self):
        rows=self.complete(dict(self.request,title='Release staging',note='Synthetic only',
            target_url='https://fixture.invalid/docs',target_environment='staging',deployment_required=True))
        pending=[x for x in rows if x['acceptance_gate']['status']=='awaiting_deployment_verification']
        self.assertTrue(pending)
        self.assertTrue(all(x['state']=='done' for x in rows))
        head=pending[0]
        data=dict(task=head['task'],seq=head['seq'],artifact=dict(environment='staging',
            url='https://fixture.invalid/docs',revision=FIXTURE_REVISION,observed=True,evidence='Synthetic owner observed stage'))
        for changes in (dict(environment='production'),dict(url='https://wrong.invalid/docs'),
                        dict(revision='b'*40),dict(observed=False)):
            self.assertRaises(ValueError,app.verify_deployment,dict(data,artifact=dict(data['artifact'],**changes)))
        done=app.verify_deployment(data)
        self.assertEqual(done['acceptance_gate']['status'],'deployment_verified')
        self.assertEqual(done['acceptance_gate']['verification'],'owner-reported')
        self.assertRaises(ValueError,app.verify_deployment,data)

    def test_predeploy_without_live_request(self):
        rows=self.complete(dict(self.request,deployment_required=False))
        self.assertTrue(all(x['state']=='done' for x in rows))
        self.assertTrue(any(x['acceptance_gate']['status']=='passed_pre_deploy' for x in rows))
        self.assertTrue(all(x['acceptance_gate']['status'] not in ('deployment_verified','awaiting_deployment_verification') for x in rows))

    def test_new_learning_requires_owner_readable_details_legacy_remains_compatible(self):
        service=app.write(dict(self.request,title='Documentation',note=''))
        first=app.claim_work(self.a,{})['task']
        self.submit(first)
        doc=app.claim_work(self.a,{})['task']
        details=learning_report()
        details.pop('acceptance_effect')
        self.assertRaisesRegex(ValueError,'acceptance_effect',self.submit,doc,learning=details)
        completed=self.submit(doc,learning=learning_report())
        with app.connect() as db:
            stored=next(x for x in app.learning_items(db) if x['id']==completed['learning_id'])
        self.assertEqual(stored['acceptance_effect'],learning_report()['acceptance_effect'])
        # Existing managed rows lack acceptance_brief, and keep their old contract.
        app.save_project(dict(id='old',profile='generic',repo='org/old'))
        with app.connect() as db, db:
            old=app.orchestrate(db,'old','Documentation','Synthetic old fixture','generic','documentation',
                routing=classify('Documentation'),request_id='old-fixture')
        task=app.claim_work(self.a,{'pipeline':old['pipeline']})['task']
        self.assertNotIn('acceptance_brief',task)
        self.assertEqual(self.submit(task,{})['state'],'done')
        with app.connect() as db,db:
            old_proposal=dict(id='old-proposal',status='proposed',title='Legacy incomplete')
            db.execute('INSERT INTO learning VALUES(?,?)',(old_proposal['id'],json.dumps(old_proposal)))
        # D69: legacy incomplete proposals are backfilled from their own record
        # and are approvable; no owner decision may lack an approve path.
        approved=app.review_learning(dict(id='old-proposal',status='accepted-for-pr'))
        self.assertEqual(approved['status'],'accepted-for-pr')
        self.assertTrue(approved['owner_summary'].strip())
