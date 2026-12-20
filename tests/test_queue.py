import unittest
from scripts.nx_assess import assess
from scripts.nx_queue import connect, ingest, transition, latest, snapshot, export, gate

REV = 'a'*40


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(':memory:')
        self.addCleanup(self.db.close)
        self.scope = ('demo', 'web')
        self.key = (*self.scope, 'application-rollback')
        self.report = assess({'README.md': '# Rollback\ndeploy'}, REV)
        self.load()

    def load(self):
        return ingest(self.db, *self.scope, self.report, self.report['revision'])

    def act(self, mode, who='reviewer', proof='case-1'):
        transition(self.db, self.key, latest(self.db, self.key)['seq'], mode,
                   who, proof, '2027-01-01')

    def test_isolation_and_idempotence(self):
        self.assertEqual(self.load(), 0)
        for scope in [('other','web'), ('demo','app')]:
            self.assertEqual(ingest(self.db, *scope, self.report, REV), 9)
            self.assertEqual(len(snapshot(self.db,*scope)),9)
        self.assertEqual(len(snapshot(self.db,*self.scope)),9)

    def test_closure_and_reopen(self):
        self.act('assign')
        self.act('accept')
        self.assertEqual(self.load(), 0)
        self.assertEqual(latest(self.db,self.key)['state'],'accepted')
        self.report = assess({'README.md':'unrelated'}, REV)
        self.assertEqual(self.load(), 1)
        current = latest(self.db,self.key)
        self.assertEqual(current['state'],'open')
        self.assertEqual(current['due'],'2027-01-01')
        self.assertEqual(current['reviewer'],'reviewer')
        self.assertIsNone(current['proof'])
        self.assertEqual(len(snapshot(self.db,*self.scope)),12)

    def test_invalid_and_stale_review(self):
        old = latest(self.db,self.key)
        self.assertRaises(ValueError,self.act,'accept')
        self.act('assign')
        self.assertRaises(ValueError,self.act,'accept','other')
        self.assertRaises(ValueError,self.act,'accept','reviewer',' ')
        self.assertRaises(ValueError,transition,self.db,self.key,old['seq'],'accept','reviewer','case')
        self.act('accept')
        self.act('reopen')
        self.assertEqual(latest(self.db,self.key)['state'],'open')

    def test_bad_import(self):
        self.report['controls'].pop()
        self.assertRaises(ValueError,self.load)
        self.assertEqual(len(snapshot(self.db,*self.scope)),9)

    def test_revision_change(self):
        self.act('assign')
        self.act('accept')
        self.report['revision']='b'*40
        self.assertEqual(self.load(),9)
        self.assertEqual(latest(self.db,self.key)['state'],'open')
        self.assertIn(self.key[-1],gate(snapshot(self.db,*self.scope),REV))

    def test_job_gate(self):
        self.assertTrue(gate([],REV))
        for r in snapshot(self.db,*self.scope):
            if r['evidence']['gate']=='release':
                self.key=(*self.scope,r['control'])
                self.act('assign')
                self.act('accept')
        job=dict(id=1,head_sha=REV,run_id=2,name='qa',conclusion='success',
                 completed_at='2026-01-01T00:00:00Z')
        def add():
            return ingest(self.db,*self.scope,dict(total_count=1,jobs=[job]),REV,True)
        add()
        self.assertIn("required-inventory-missing",gate(snapshot(self.db,*self.scope),REV))
        job.update(id=2,name='gitleaks',conclusion='failure')
        add()
        self.assertEqual(add(),0)
        self.key=(*self.scope,'job-2')
        self.act('assign')
        self.act('accept')
        rows=snapshot(self.db,*self.scope)
        self.assertIn('job-2',gate(rows,REV))
        self.assertEqual(export(rows,*self.scope)[0]['reviewer'],'reviewer')

    def test_packet_revocation(self):
        from scripts.nx_queue import packet
        self.assertRaises(ValueError,packet,self.db,self.key,latest(self.db,self.key)['seq'])
        self.act('assign')
        seq = latest(self.db,self.key)['seq']
        work = packet(self.db,self.key,seq)
        self.assertEqual(work['permissions'],[])
        self.assertEqual(work['revision'],REV)
        self.assertEqual(work['owner'],'devops-engineer')
        self.act('accept')
        self.assertRaises(ValueError,packet,self.db,self.key,seq)

    def test_worker_rejects_wrong_revision_and_stale_assignment(self):
        from unittest.mock import patch
        from scripts.nx_verify_packet import verify
        self.act('assign')
        seq = latest(self.db,self.key)['seq']
        with patch('scripts.nx_verify_packet.scan', return_value=assess({},'b'*40)):
            self.assertRaises(ValueError,verify,self.db,self.key,seq,'fixture')
        with patch('scripts.nx_verify_packet.scan', return_value=assess({},REV)):
            self.assertFalse(verify(self.db,self.key,seq,'fixture')['reproduced'])
        self.act('accept')
        self.assertRaises(ValueError,verify,self.db,self.key,seq,'fixture')

    def test_untrusted_feedback(self):
        from scripts.nx_queue import packet, response_form, submit
        self.act('assign')
        seq=latest(self.db,self.key)['seq']
        form=response_form(packet(self.db,self.key,seq))
        form.update(recommendation='Verify',retest='Repeat drill',unknowns=['scope'])
        for changes in (dict(project='other'),dict(control='other'),dict(owner='other'),
                        dict(component='other'),dict(revision='b'*40),dict(sequence=seq+1),
                        dict(accepted=True),dict(disposition='supported'),dict(unknowns=[]),
                        dict(evidence_ids=['../secret']),dict(retest='')):
            self.assertRaises(ValueError,submit,self.db,self.key,seq,{**form,**changes})
        submit(self.db,self.key,seq,form)
        row=latest(self.db,self.key)
        self.assertEqual(row['state'],'review')
        self.assertIn(self.key[-1],gate(snapshot(self.db,*self.scope),REV))
        self.assertRaises(ValueError,submit,self.db,self.key,seq,form)
        self.act('reopen')
        self.assertNotIn('response',latest(self.db,self.key))
