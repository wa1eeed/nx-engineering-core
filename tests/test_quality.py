"""Strict engine integration fixtures, not empirical model/design benchmarks."""
import os
import hashlib
import hmac
import json
import tempfile
import unittest
from unittest.mock import patch
from test_service import app, acceptance_report, design_report
import nx_quality as q

A='a'*40
B='b'*40
C='c'*40

class StrictQualityTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        for p in (patch.object(app,'DB',d.name+'/db'),patch.object(app,'PROJECTS',{}),patch.dict(os.environ,{'NX_QUALITY_PROJECTS':'*','NX_QUALITY_WORKFLOWS':'{"org/ibp":["CI"]}'})):
            p.start(); self.addCleanup(p.stop)
        app.init()
        app.save_project(dict(id='ibp',profile='ibp',repo='org/ibp'))
        self.codex=self.actor('codex','both')
        self.codex2=self.actor('codex','both')
        self.claude=self.actor('claude','review')
        self.muse=self.actor('muse','both')
    def actor(self,family,mode):
        created=app.save_mcp_provider(dict(name=family,scopes='write',family=family,mode=mode))['created']
        return app.mcp_identity('Bearer '+created['token'])
    def named_actor(self,name,**extra):
        created=app.save_mcp_provider(dict(name=name,scopes='write',**extra))['created']
        return app.mcp_identity('Bearer '+created['token'])
    def request(self,flow='documentation',title='توثيق دليل المطور'):
        return app.write(dict(mode='service',project='ibp',title=title,note='',flow=flow,idempotency_key='quality-'+flow))
    def claim(self,actor):
        return app.claim_work(actor,{'project':'ibp'})['task']
    def finish(self,actor,row,rev=A,state='done',**extra):
        data=acceptance_report(row); data['acceptance']['revision']=rev
        if 'artifact' in data['acceptance']: data['acceptance']['artifact']['revision']=rev
        if row['expert']=='documentation-engineer': extra.setdefault('learning',dict(kind='none',summary='No shared lesson in fixture'))
        return app.update_work(actor,dict(task=row['task'],claim_id=row['claim_id'],seq=row['seq'],state=state,evidence='Synthetic fixture',**data,**design_report(row),**extra),True)
    def writer(self):
        self.request()
        packet=app.claim_work(self.codex,{'project':'ibp'})
        self.assertIn('binding task scope and conflict resolution',packet['instructions'])
        self.assertIn('not a universal redesign instruction',packet['instructions'])
        self.finish(self.codex,packet['task'])
        doc=self.claim(self.codex)
        self.assertEqual(doc['expert'],'documentation-engineer')
        with self.assertRaises(ValueError): self.finish(self.codex,doc,B,change_set=dict(base_revision=C,changed_paths=['README.md']))
        self.finish(self.codex,doc,B,change_set=dict(base_revision=A,changed_paths=['README.md']))
        return doc
    def final_reviewer(self):
        self.assertIsNone(self.claim(self.codex2))
        qa=self.claim(self.claude)
        self.assertEqual(qa['expert'],'qa-engineer')
        with self.assertRaises(ValueError): self.finish(self.claude,qa,C)
        self.finish(self.claude,qa,B)
        self.assertIsNone(self.claim(self.claude))
        self.receipts(C)
        self.assertIsNone(self.claim(self.claude))
        self.receipts(B)
        final=self.claim(self.claude)
        self.assertEqual(final['expert'],'code-reviewer')
        return final
    def receipts(self,revision):
        with app.connect() as db:
            q.record_ci(db,dict(repository=dict(full_name='org/ibp'),workflow_run=dict(head_sha=revision,name='CI',id=1,updated_at='2026-12-21T00:00:00Z',status='completed',conclusion='success')))
            q.record_pr(db,dict(repository=dict(full_name='org/ibp'),pull_request=dict(number=7,state='open',updated_at='2026-12-21T00:00:00Z',head=dict(sha=revision,repo=dict(full_name='org/ibp')))))
    def test_independence_revision_and_authenticated_receipt_gate(self):
        self.writer(); final=self.final_reviewer()
        with app.connect() as db:
            db.execute("UPDATE quality_ci SET conclusion='failure' WHERE revision=?",(B,))
        with self.assertRaises(ValueError): self.finish(self.claude,final,B)
        with app.connect() as db:
            db.execute("UPDATE quality_ci SET conclusion='success' WHERE revision=?",(B,))
        result=self.finish(self.claude,final,B)
        self.assertEqual(result['quality_verification']['pull_request'],7)
    def test_parallel_readers_not_writers_and_intake_scope(self):
        self.request('enterprise','تصميم لوحة التحكم')
        first=self.claim(self.codex); second=self.claim(self.codex2)
        self.assertNotEqual(first['task'],second['task'])
        self.assertEqual(first['stage'],second['stage'])
        self.assertEqual(first['quality_access'],'read')
        self.assertFalse(q.compatible(dict(first,quality_access='write'),[first,second]))
        self.assertEqual(self.request('project-intelligence','فهم تصميم المشروع')['experts'],['technical-lead'])
    def test_visual_signature_candidate_and_metrics(self):
        doc=self.writer()
        final=self.final_reviewer()
        packet=dict(pipeline=doc['pipeline'],repository='org/ibp',base_revision=A,revision=B,surfaces=[dict(route='/docs',viewports=[dict(width=w,checked=10,overflow=False,unreadable=0,unknown_contrast=0,page_errors=0,before_sha256='a'*64,after_sha256='b'*64) for w in (390,1440)])])
        secret='a'*32
        def receive(p,signed=True):
            raw=json.dumps(p).encode()
            sig='sha256='+hmac.new(secret.encode(),raw,hashlib.sha256).hexdigest() if signed else 'fake'
            with app.connect() as db:
                return q.receive_visual(db,raw,sig,secret,app.latest_rows(db))
        with self.assertRaises(ValueError): receive(packet,False)
        with self.assertRaises(ValueError): receive(dict(packet,revision=C))
        packet['surfaces'][0]['viewports'][0]['unreadable']=1
        with self.assertRaises(ValueError): receive(packet)
        packet['surfaces'][0]['viewports'][0]['unreadable']=0
        self.assertTrue(receive(packet)['accepted'])
    def test_worker_preflight_requires_exact_scope_and_does_not_claim(self):
        self.request()
        args=dict(project='ibp',repo='org/ibp',family='codex',revision=A)
        executor=self.actor('codex','execute')
        with patch.dict(os.environ,{'NX_REVISION':A,'NX_QUALITY_PROJECTS':'ibp','NX_GITHUB_WEBHOOK_SECRET':'x'*32}):
            self.assertTrue(app.worker_preflight(executor,args)['ready'])
            for actor,params in ((self.codex,args),(self.claude,args),(executor,dict(args,revision=B)),(executor,dict(args,repo='org/other'))):
                with self.assertRaises(ValueError): app.worker_preflight(actor,params)
            with app.connect() as db:
                self.assertFalse(any(r['state']=='running' for r in app.latest_rows(db)))
            for selection in ('*','core,ibp'):
                with patch.dict(os.environ,{'NX_QUALITY_PROJECTS':selection}):
                    self.assertTrue(app.worker_preflight(executor,args)['ready'])
            with patch.dict(os.environ,{'NX_QUALITY_PROJECTS':'core'}):
                with self.assertRaises(ValueError): app.worker_preflight(executor,args)
            with patch.dict(os.environ,{'NX_GITHUB_WEBHOOK_SECRET':''}):
                with self.assertRaises(ValueError): app.worker_preflight(executor,args)
            with patch.dict(os.environ,{'NX_QUALITY_WORKFLOWS':'{}'}):
                with self.assertRaises(ValueError): app.worker_preflight(executor,args)

    def test_strict_only_claim_skips_legacy_requests(self):
        with patch.dict(os.environ,{'NX_QUALITY_PROJECTS':''}):
            self.request()
        self.assertIsNone(app.claim_work(self.codex,dict(project='ibp',flow='documentation',strict_only=True))['task'])
        self.assertIsNotNone(self.claim(self.codex))

    def test_native_multi_flow_and_ci_ready_review(self):
        self.writer()
        args=dict(project='ibp',flows=['engineering','documentation'],strict_only=True,review_ci=True)
        self.assertIsNone(app.claim_work(self.claude,args)['task'])
        self.receipts(B)
        packet=app.claim_work(self.claude,args)
        self.assertEqual(packet['task']['expert'],'qa-engineer')
        self.assertEqual(packet['quality_receipts']['ci_runs'],{'CI':1})
        self.assertEqual(packet['quality_candidate'],B)
        with self.assertRaises(ValueError): app.claim_work(self.codex,dict(project='ibp',flows=['office','nonexistent']))

    def test_bounded_rework(self):
        doc=self.writer(); final=self.final_reviewer()
        self.finish(self.claude,final,B,state='blocked',rework=dict(writer_task=doc['task'],reason='Observed regression'))
        reopened=self.claim(self.codex)
        self.assertEqual(reopened['task'],doc['task'])
        self.assertEqual(reopened['quality_attempt'],1)
        self.finish(self.codex,reopened,C,change_set=dict(base_revision=B,changed_paths=['README.md']))
        self.assertIsNone(self.claim(self.codex2))

    def test_unclassified_muse_nx_auto_classified_claim_progress_finish(self):
        muse_nx=self.named_actor('Muse NX')
        with app.connect() as db:
            self.assertEqual(q.profile(db,muse_nx),{})
        self.request()
        packet=app.claim_work(muse_nx,{'project':'ibp'})
        row=packet['task']
        self.assertIsNotNone(row)
        self.assertEqual(row['state'],'running')
        self.assertEqual(row['executor_name'],'Muse NX')
        self.assertEqual(row['executor_family'],'muse')
        with app.connect() as db:
            self.assertEqual(q.profile(db,muse_nx),dict(family='muse',mode='both'))
            persisted=db.execute('SELECT family,mode FROM executor_profiles WHERE id=?',(muse_nx['id'],)).fetchone()
            self.assertEqual(persisted,('muse','both'))
        progressed=app.update_work(muse_nx,dict(task=row['task'],claim_id=row['claim_id'],
                                                seq=row['seq'],note='Working on it'))
        self.assertEqual(progressed['state'],'running')
        self.assertEqual(progressed['seq'],row['seq']+1)
        self.assertEqual(self.finish(muse_nx,progressed)['state'],'done')
        # Strict write stage: muse execute/both may author, not only review.
        doc=self.claim(muse_nx)
        self.assertEqual(doc['expert'],'documentation-engineer')
        self.assertEqual(doc['quality_access'],'write')
        self.assertEqual(doc['executor_family'],'muse')
        done=self.finish(muse_nx,doc,B,change_set=dict(base_revision=A,changed_paths=['README.md']))
        self.assertEqual(done['state'],'done')
        self.assertEqual(done['executor_family'],'muse')

    def test_muse_sole_executor_reviews_own_pipeline_honestly(self):
        muse_nx=self.named_actor('Muse NX')
        self.request()
        self.finish(muse_nx,self.claim(muse_nx))
        doc=self.claim(muse_nx)
        self.finish(muse_nx,doc,B,change_set=dict(base_revision=A,changed_paths=['README.md']))
        qa=self.claim(muse_nx)
        self.assertEqual(qa['expert'],'qa-engineer')
        self.assertEqual(qa['executor_family'],'muse')
        self.finish(muse_nx,qa,B)
        # Final review waits for authenticated receipts, with diagnostics.
        waiting=app.claim_work(muse_nx,{'project':'ibp'})
        self.assertIsNone(waiting['task'])
        self.assertGreaterEqual(waiting['diagnostics']['counts']['waiting_for_evidence'],1)
        self.assertIn('waiting_for_evidence=',waiting['message'])
        self.receipts(B)
        final=self.claim(muse_nx)
        self.assertEqual(final['expert'],'code-reviewer')
        self.assertEqual(final['executor_family'],'muse')
        result=self.finish(muse_nx,final,B)
        self.assertEqual(result['state'],'done')
        self.assertEqual(result['quality_verification']['verification'],
                         'github-ci-and-same-family-muse-review')
        self.assertEqual(result['quality_verification']['executor_family'],'muse')
        self.assertEqual(result['quality_verification']['author_families'],['muse'])

    def test_claim_diagnostics_count_reasons_for_unclassified_provider(self):
        other=self.named_actor('Other NX')
        self.request()
        waiting=app.claim_work(other,{'project':'ibp'})
        self.assertIsNone(waiting['task'])
        self.assertGreaterEqual(waiting['diagnostics']['counts']['provider_unclassified'],1)
        self.assertIn('provider_unclassified=',waiting['message'])
        self.assertIn('unclassified',waiting['message'])
        self.assertIsNone(waiting['diagnostics']['provider'])
        # A filter that excludes the open task is counted separately.
        waiting=app.claim_work(self.codex,{'project':'ibp','flow':'engineering'})
        self.assertIsNone(waiting['task'])
        self.assertGreaterEqual(waiting['diagnostics']['counts']['filter_mismatch'],1)

    def test_transitions_open_running_done(self):
        self.assertIn('running',app.TRANSITIONS['open'])
        self.assertIn('done',app.TRANSITIONS['open'])
        for state in ('done','blocked','review'):
            self.assertIn(state,app.TRANSITIONS['running'])
        self.assertIn('open',app.TRANSITIONS['waiting'])
        row=app.write(dict(mode='manual',project='ibp',expert='backend-engineer',
                           title='Manual transition fixture',note=''))
        self.assertEqual(row['state'],'open')
        row=app.write(dict(task=row['task'],seq=row['seq'],state='running',note='Started'))
        self.assertEqual(row['state'],'running')
        row=app.write(dict(task=row['task'],seq=row['seq'],state='done',note='Finished'))
        self.assertEqual(row['state'],'done')
        row=app.write(dict(mode='manual',project='ibp',expert='backend-engineer',
                           title='Manual direct finish fixture',note=''))
        row=app.write(dict(task=row['task'],seq=row['seq'],state='done',note='Finished'))
        self.assertEqual(row['state'],'done')

if __name__=='__main__': unittest.main()
